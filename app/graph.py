"""Explainable bipartite graph construction and relationship analysis."""
from __future__ import annotations
from collections import defaultdict, deque
from typing import Any

def build_graph(incidents: list[dict[str, Any]], min_shared: int = 1) -> dict[str, Any]:
    """Build incident-indicator graph and incident relationships from exact shared indicators."""
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    incident_ids = {int(item["id"]) for item in incidents}
    indicator_incidents: dict[tuple[str, str], list[int]] = defaultdict(list)
    for incident in incidents:
        iid = int(incident["id"])
        nodes.append({"id": f"i:{iid}", "kind": "incident", "label": f"Case #{iid}", "title": incident["title"], "status": incident["status"]})
        for indicator in incident.get("indicators", []):
            indicator_incidents[(indicator["type"], indicator["value"])].append(iid)
    indicator_nodes: dict[tuple[str, str], str] = {}
    for key, linked_ids in sorted(indicator_incidents.items()):
        kind, value = key
        node_id = f"e:{kind}:{value}"
        indicator_nodes[key] = node_id
        nodes.append({"id": node_id, "kind": kind, "label": value, "incident_count": len(linked_ids)})
        for iid in sorted(set(linked_ids)):
            edges.append({"source": f"i:{iid}", "target": node_id, "kind": "contains"})
    related: dict[tuple[int, int], list[dict[str, str]]] = defaultdict(list)
    for (kind, value), linked_ids in indicator_incidents.items():
        unique_ids = sorted(set(linked_ids))
        for index, left in enumerate(unique_ids):
            for right in unique_ids[index + 1:]: related[(left, right)].append({"type": kind, "value": value})
    for (left, right), shared in sorted(related.items()):
        if len(shared) >= min_shared:
            edges.append({"source": f"i:{left}", "target": f"i:{right}", "kind": "related", "shared_count": len(shared), "evidence": shared})
    return {"nodes": nodes, "edges": edges, "summary": {"incident_count": len(incident_ids), "indicator_count": len(indicator_nodes), "relationship_count": sum(1 for edge in edges if edge["kind"] == "related")}}

def breadth_first_incidents(graph: dict[str, Any], start_node: str, max_depth: int = 2) -> list[str]:
    """BFS over incident-to-incident links with a bounded depth."""
    adjacency: dict[str, set[str]] = defaultdict(set)
    for edge in graph["edges"]:
        if edge["kind"] == "related":
            adjacency[edge["source"]].add(edge["target"]); adjacency[edge["target"]].add(edge["source"])
    if start_node not in adjacency: return [start_node] if any(n["id"] == start_node for n in graph["nodes"]) else []
    seen = {start_node}; queue = deque([(start_node, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth >= max_depth: continue
        for neighbour in sorted(adjacency[node]):
            if neighbour not in seen: seen.add(neighbour); queue.append((neighbour, depth + 1))
    return sorted(seen)
