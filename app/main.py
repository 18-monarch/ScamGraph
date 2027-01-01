from __future__ import annotations

import csv
import io
import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.database import Database
from app.graph import build_graph, breadth_first_incidents
from app.indicators import SUPPORTED_TYPES, extract_indicators, normalize_indicator
from app.schemas import IncidentCreate, LoginRequest, RegisterRequest, ReviewRequest
from app.security import hash_password, hash_token, new_csrf_token, new_session_token, session_expiry, verify_password

BASE_DIR = Path(__file__).resolve().parent


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_app(db_path: str | Path | None = None, seed_demo: bool | None = None) -> FastAPI:
    database_path = db_path or os.getenv("SCAMGRAPH_DATABASE", "./data/scamgraph.db")
    initialize_schema = os.getenv("SCAMGRAPH_AUTO_MIGRATE", "true").lower() == "true"
    db = Database(database_path, initialize_schema=initialize_schema)
    app = FastAPI(title="ScamGraph API", version="1.0.0",
                  description="Explainable graph-based fraud incident relationship analysis")
    app.state.db = db
    app.state.session_hours = int(os.getenv("SCAMGRAPH_SESSION_HOURS", "8"))
    app.state.cookie_secure = os.getenv("SCAMGRAPH_COOKIE_SECURE", "false").lower() == "true"
    if seed_demo if seed_demo is not None else os.getenv("SCAMGRAPH_SEED_DEMO", "false").lower() == "true":
        seed_demo_data(db)

    def current_user(request: Request) -> dict[str, Any]:
        token = request.cookies.get("sg_session")
        if not token:
            raise HTTPException(401, "Authentication required")
        row = db.one(
            "SELECT u.id,u.name,u.email,u.role,s.expires_at FROM sessions s "
            "JOIN users u ON u.id=s.user_id WHERE s.token_hash=?", (hash_token(token),))
        if not row or row["expires_at"] <= now_iso():
            if row:
                db.execute("DELETE FROM sessions WHERE token_hash=?", (hash_token(token),))
            raise HTTPException(401, "Session is invalid or expired. Please sign in again.")
        return dict(row)

    def analyst(user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
        if user["role"] not in {"analyst", "admin"}:
            raise HTTPException(403, "Analyst access required")
        return user

    def set_cookie(response: Response, name: str, value: str, *, httponly: bool, max_age: int) -> None:
        response.set_cookie(name, value, httponly=httponly, secure=app.state.cookie_secure,
                            samesite="lax", max_age=max_age, path="/")

    @app.middleware("http")
    async def csrf_guard(request: Request, call_next):
        if request.method in {"POST", "PUT", "PATCH", "DELETE"} and request.url.path.startswith("/api/"):
            cookie = request.cookies.get("sg_csrf", "")
            header = request.headers.get("x-csrf-token", "")
            if not cookie or not header or not secrets.compare_digest(cookie, header):
                return Response('{"detail":"Security token missing or invalid. Refresh and retry."}',
                                status_code=403, media_type="application/json")
            session_token = request.cookies.get("sg_session")
            if session_token:
                row = db.one("SELECT csrf_hash FROM sessions WHERE token_hash=?", (hash_token(session_token),))
                if row and not secrets.compare_digest(row["csrf_hash"], hash_token(cookie)):
                    return Response('{"detail":"Security token does not match this session."}',
                                    status_code=403, media_type="application/json")
        return await call_next(request)

    @app.get("/api/health")
    def health():
        return {"status": "ok", "service": "ScamGraph", "version": "1.0.0"}

    @app.get("/api/auth/csrf")
    def csrf(request: Request, response: Response):
        token = request.cookies.get("sg_csrf")
        if not token or len(token) < 32:
            token = new_csrf_token()
            set_cookie(response, "sg_csrf", token, httponly=False, max_age=86400)
        response.headers["Cache-Control"] = "no-store"
        return {"csrf_token": token}

    @app.post("/api/auth/register", status_code=201)
    def register(payload: RegisterRequest):
        email = payload.email.strip().lower()
        if db.one("SELECT id FROM users WHERE email=?", (email,)):
            raise HTTPException(409, "An account with this email already exists")
        user_id = db.insert_id(
            "INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
            (payload.name.strip(), email, hash_password(payload.password), "reporter", now_iso()))
        return {"message": "Account created. Please sign in.", "user_id": user_id}

    @app.post("/api/auth/login")
    def login(payload: LoginRequest, request: Request, response: Response):
        row = db.one("SELECT * FROM users WHERE email=?", (payload.email.strip().lower(),))
        if not row or not verify_password(payload.password, row["password_hash"]):
            raise HTTPException(401, "Email or password is incorrect")
        csrf_token = request.cookies.get("sg_csrf")
        if not csrf_token:
            raise HTTPException(403, "Security token missing. Refresh the sign-in page.")
        token = new_session_token()
        created = now_iso()
        db.execute(
            "INSERT INTO sessions(token_hash,user_id,csrf_hash,expires_at,created_at) VALUES(?,?,?,?,?)",
            (hash_token(token), row["id"], hash_token(csrf_token), session_expiry(app.state.session_hours), created))
        set_cookie(response, "sg_session", token, httponly=True, max_age=app.state.session_hours * 3600)
        return {"user": {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}}

    @app.post("/api/auth/logout")
    def logout(request: Request, response: Response, user=Depends(current_user)):
        token = request.cookies.get("sg_session")
        if token:
            db.execute("DELETE FROM sessions WHERE token_hash=?", (hash_token(token),))
        response.delete_cookie("sg_session", path="/")
        return {"message": "Signed out"}

    @app.get("/api/auth/me")
    def me(user=Depends(current_user)):
        return {"user": {key: user[key] for key in ("id", "name", "email", "role")}}

    def serialize_incident(row: Any, show_reporter: bool = False) -> dict[str, Any]:
        indicators = db.all(
            "SELECT x.kind,x.display_value,ii.source FROM indicators x "
            "JOIN incident_indicators ii ON ii.indicator_id=x.id WHERE ii.incident_id=? ORDER BY x.kind,x.display_value",
            (row["id"],))
        result = {key: row[key] for key in ("id", "title", "description", "category", "source_channel",
                                             "status", "created_at", "review_note", "reviewed_at")}
        result["indicators"] = [{"type": x["kind"], "value": x["display_value"], "source": x["source"]}
                                for x in indicators]
        if show_reporter:
            result["reporter"] = row["reporter_name"]
        return result

    def save_indicator(incident_id: int, kind: str, value: str, source: str) -> None:
        canonical = normalize_indicator(kind, value)
        db.execute("INSERT INTO indicators(kind,normalized_value,display_value,first_seen_at) VALUES(?,?,?,?) ON CONFLICT DO NOTHING",
                   (kind, canonical, value.strip(), now_iso()))
        row = db.one("SELECT id FROM indicators WHERE kind=? AND normalized_value=?", (kind, canonical))
        db.execute("INSERT INTO incident_indicators(incident_id,indicator_id,source) VALUES(?,?,?) ON CONFLICT DO NOTHING",
                   (incident_id, row["id"], source))

    @app.post("/api/incidents", status_code=201)
    def create_incident(payload: IncidentCreate, user=Depends(current_user)):
        found: dict[tuple[str, str], tuple[str, str, str]] = {}
        manual = set()
        for item in extract_indicators(payload.title + " " + payload.description):
            canonical = normalize_indicator(item["type"], item["value"])
            found[(item["type"], canonical)] = (item["type"], item["value"], "extracted")
        for item in payload.indicators:
            kind = item.type.lower().strip()
            if kind not in SUPPORTED_TYPES:
                raise HTTPException(422, f"Unsupported indicator type: {kind}")
            try:
                canonical = normalize_indicator(kind, item.value)
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
            found[(kind, canonical)] = (kind, item.value, "manual")
            manual.add((kind, canonical))
        if not found:
            raise HTTPException(422, "Add at least one valid indicator or include one in the description")
        created = now_iso()
        incident_id = db.insert_id(
            "INSERT INTO incidents(title,description,category,source_channel,reporter_id,created_at) VALUES(?,?,?,?,?,?)",
            (payload.title.strip(), payload.description.strip(), payload.category.lower(),
             payload.source_channel.lower(), user["id"], created))
        for kind, value, source in found.values():
            save_indicator(incident_id, kind, value, source)
        db.audit(user["id"], incident_id, "incident.created", {"indicator_count": len(found)}, created)
        row = db.one("SELECT i.*,u.name AS reporter_name FROM incidents i JOIN users u ON u.id=i.reporter_id WHERE i.id=?",
                     (incident_id,))
        return serialize_incident(row, show_reporter=user["role"] in {"analyst", "admin"})

    @app.get("/api/incidents")
    def list_incidents(user=Depends(current_user), limit: int = 100):
        limit = max(1, min(limit, 250))
        where = "" if user["role"] in {"analyst", "admin"} else "WHERE i.reporter_id=?"
        params = (limit,) if not where else (user["id"], limit)
        rows = db.all(
            "SELECT i.*,u.name AS reporter_name FROM incidents i JOIN users u ON u.id=i.reporter_id "
            + where + " ORDER BY i.created_at DESC LIMIT ?", params)
        return {"incidents": [serialize_incident(row, user["role"] in {"analyst", "admin"}) for row in rows]}

    @app.get("/api/incidents/{incident_id}")
    def get_incident(incident_id: int, user=Depends(current_user)):
        row = db.one("SELECT i.*,u.name AS reporter_name FROM incidents i JOIN users u ON u.id=i.reporter_id WHERE i.id=?",
                     (incident_id,))
        if not row or (user["role"] == "reporter" and row["reporter_id"] != user["id"]):
            raise HTTPException(404, "Incident not found")
        return serialize_incident(row, user["role"] in {"analyst", "admin"})

    @app.post("/api/incidents/{incident_id}/review")
    def review_incident(incident_id: int, payload: ReviewRequest, user=Depends(analyst)):
        row = db.one("SELECT id,status FROM incidents WHERE id=?", (incident_id,))
        if not row:
            raise HTTPException(404, "Incident not found")
        if row["status"] != "submitted":
            raise HTTPException(409, "Only submitted incidents can be reviewed")
        when = now_iso()
        db.execute("UPDATE incidents SET status=?,analyst_id=?,review_note=?,reviewed_at=? WHERE id=?",
                   (payload.decision, user["id"], payload.note.strip(), when, incident_id))
        db.audit(user["id"], incident_id, f"incident.{payload.decision}", {"note": payload.note.strip()}, when)
        return {"message": "Review saved", "incident_id": incident_id, "status": payload.decision}

    def all_incidents(limit: int = 500) -> list[dict[str, Any]]:
        rows = db.all("SELECT i.*,u.name AS reporter_name FROM incidents i JOIN users u ON u.id=i.reporter_id "
                      "ORDER BY i.created_at DESC LIMIT ?", (limit,))
        return [serialize_incident(row, True) for row in rows]

    @app.get("/api/graph")
    def graph(user=Depends(analyst), min_shared: int = 1, limit: int = 250):
        result = build_graph(all_incidents(max(1, min(limit, 500))), max(1, min(min_shared, 10)))
        result["notice"] = "Shared indicators are investigative leads for human review, not proof of wrongdoing."
        return result

    @app.get("/api/graph/neighborhood/{incident_id}")
    def neighborhood(incident_id: int, depth: int = 2, user=Depends(analyst)):
        result = build_graph(all_incidents())
        start = f"i:{incident_id}"
        if not any(node["id"] == start for node in result["nodes"]):
            raise HTTPException(404, "Incident not found")
        keep = set(breadth_first_incidents(result, start, max(0, min(depth, 4))))
        related = [edge for edge in result["edges"] if edge["kind"] == "related"
                   and edge["source"] in keep and edge["target"] in keep]
        entity_ids = {f"e:{e['type']}:{e['value']}" for edge in related for e in edge["evidence"]}
        contains = [edge for edge in result["edges"] if edge["kind"] == "contains"
                    and edge["source"] in keep and edge["target"] in entity_ids]
        ids = keep | entity_ids
        return {"nodes": [node for node in result["nodes"] if node["id"] in ids],
                "edges": contains + related,
                "summary": {"incident_count": len(keep), "relationship_count": len(related)}}

    @app.get("/api/analytics/summary")
    def analytics(user=Depends(analyst)):
        counts = {r["status"]: r["count"] for r in db.all("SELECT status,COUNT(*) AS count FROM incidents GROUP BY status")}
        unique = db.one("SELECT COUNT(*) AS count FROM indicators")["count"]
        shared = db.one("SELECT COUNT(*) AS count FROM (SELECT indicator_id FROM incident_indicators "
                        "GROUP BY indicator_id HAVING COUNT(*)>1)")["count"]
        return {"total_incidents": sum(counts.values()), "submitted": counts.get("submitted", 0),
                "reviewed": counts.get("reviewed", 0), "rejected": counts.get("rejected", 0),
                "unique_indicators": unique, "shared_indicators": shared}

    @app.get("/api/audit")
    def audit(user=Depends(analyst), limit: int = 100):
        rows = db.all("SELECT a.*,u.name AS actor_name FROM audit_events a LEFT JOIN users u "
                      "ON u.id=a.actor_id ORDER BY a.created_at DESC LIMIT ?", (max(1, min(limit, 250)),))
        return {"events": [{"id": r["id"], "actor": r["actor_name"], "incident_id": r["incident_id"],
                            "action": r["action"], "details": json.loads(r["details_json"]),
                            "created_at": r["created_at"]} for r in rows]}

    @app.get("/api/reports/export.csv")
    def export_csv(user=Depends(analyst)):
        rows = db.all("SELECT i.id,i.title,i.category,i.source_channel,i.status,i.created_at,u.name AS reporter "
                      "FROM incidents i JOIN users u ON u.id=i.reporter_id ORDER BY i.id")
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["incident_id", "title", "category", "source_channel", "status", "created_at", "reporter"])
        for row in rows:
            values = []
            for value in row:
                if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                    value = "'" + value
                values.append(value)
            writer.writerow(values)
        return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
                                 headers={"Content-Disposition": "attachment; filename=scamgraph-incidents.csv"})

    app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(BASE_DIR / "static" / "index.html")

    return app


def seed_demo_data(db: Database) -> None:
    """Seed fictional cases once; credentials are configurable for hosted demo setup."""
    if db.one("SELECT id FROM users LIMIT 1"):
        return
    now = now_iso()
    analyst_email = os.getenv("SCAMGRAPH_DEMO_ANALYST_EMAIL", "analyst@scamgraph.local").strip().lower()
    analyst_password = os.getenv("SCAMGRAPH_DEMO_ANALYST_PASSWORD", "Analyst@12345")
    analyst_id = db.insert_id(
        "INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
        ("ScamGraph Analyst", analyst_email, hash_password(analyst_password), "analyst", now),
    )
    samples = [
        ("Suspicious parcel fee message", "Parcel message asks recipient to visit https://parcel-check.example/verify. Contact: +919876543210", "phishing", "sms"),
        ("Unexpected verification link", "Unsolicited text references parcel-check.example/verify and +919876543210.", "phishing", "messaging"),
        ("Unsolicited payment request", "Caller requests a fee through claimsdesk@okexample.", "payment_request", "phone"),
        ("Suspicious support profile", "Social message references claimsdesk@okexample and requests an OTP.", "impersonation", "social"),
        ("Unrelated investment promotion", "Unknown promoter shares https://market-bonus.example/join.", "investment", "social"),
    ]
    for title, description, category, channel in samples:
        incident_id = db.insert_id(
            "INSERT INTO incidents(title,description,category,source_channel,reporter_id,created_at) VALUES(?,?,?,?,?,?)",
            (title, description, category, channel, analyst_id, now),
        )
        for item in extract_indicators(description):
            canonical = normalize_indicator(item["type"], item["value"])
            db.execute(
                "INSERT INTO indicators(kind,normalized_value,display_value,first_seen_at) VALUES(?,?,?,?) ON CONFLICT DO NOTHING",
                (item["type"], canonical, item["value"], now),
            )
            entity = db.one(
                "SELECT id FROM indicators WHERE kind=? AND normalized_value=?",
                (item["type"], canonical),
            )
            db.execute(
                "INSERT INTO incident_indicators(incident_id,indicator_id,source) VALUES(?,?,?) ON CONFLICT DO NOTHING",
                (incident_id, entity["id"], "seed"),
            )
    db.audit(analyst_id, None, "demo.seeded", {"sample_incidents": len(samples)}, now)
