# Z-Notation Starter Specification

This is a teaching-oriented formalisation starter. It is not a machine-checked Z specification.

## State schema (informal Z style)
ScamState
    users: USERID -> USER
    incidents: INCIDENTID -> INCIDENT
    indicators: INDICATORID -> INDICATOR
    links: INCIDENTID <-> INDICATORID
    sessions: TOKEN -> USERID
    reviewedBy: INCIDENTID -> USERID

## Invariants
- Every link references an existing incident and indicator.
- Every session references an existing user.
- A reporter can read only incidents whose reporterId equals that userId.
- A review actor must have analyst or admin role.
- Only an incident in Submitted state can transition to Reviewed or Rejected.
- A related graph edge exists only when two incidents share an exact canonical indicator.
- Every related edge carries at least one matching indicator as evidence.

## CreateIncident operation (pre/post conditions)
Pre: authenticated user exists; title and description are non-empty; every supplied indicator type is supported and normalisable.
Post: exactly one new incident exists for the authenticated reporter; associations exist for each distinct canonical indicator; an audit event records creation.

## ReviewIncident operation
Pre: actor role in {Analyst, Admin}; incident state = Submitted; decision in {Reviewed, Rejected}.
Post: incident state equals decision; reviewer and review time are stored; audit event exists.

## Graph relation
Related(i,j) iff there exists e such that (i,e) in links and (j,e) in links. Evidence(i,j) is the set of all such e. Therefore Related(i,j) implies Evidence(i,j) is non-empty.
