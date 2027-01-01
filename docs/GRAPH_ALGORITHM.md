# Graph Model and Algorithms

## Bipartite model
Let I be the set of incident nodes and E the set of indicator nodes. Let A be the incidence relation where (i,e) belongs to A if incident i contains canonical indicator e.

Two incidents i and j are related if there exists at least one indicator e such that (i,e) and (j,e) are in A. The relationship stores the exact shared indicator set as evidence.

## Algorithms
1. Canonicalisation: normalise supported indicator formats before lookup.
2. Graph construction: create one incident node per report and one indicator node per unique (type,value).
3. Contains edges: connect each incident to its indicators.
4. Pair generation: for each indicator, enumerate unique incident pairs that contain it.
5. Evidence aggregation: aggregate multiple shared indicators for the same incident pair.
6. Breadth-first search: traverse related-incident edges up to a caller-specified depth.

## Complexity
Let N be incidents, M be unique indicators and A be incident-indicator associations. Node and contains-edge construction is O(N + M + A). Pair generation for each indicator e costs O(d(e)^2), where d(e) is the number of incidents containing e. Total pair-generation cost is O(sum_e d(e)^2). BFS on the projected incident graph is O(Vr + Er) within the visited neighbourhood.

High-degree common identifiers can produce many candidate pairs. The prototype caps records and supports a min_shared threshold. A production system should add rate limits, partitioning and careful controls for generic identifiers.

## Interpretation
Exact shared-indicator relationships are transparent but may be noisy. A shared phone number, IP address, public computer or recycled handle can have innocent explanations. A relationship is not proof of identity, coordination or criminal activity.
