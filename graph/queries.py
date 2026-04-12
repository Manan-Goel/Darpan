"""
Darpan — Cypher Query Templates
Predefined queries for graph traversal, subgraph extraction, and analysis.
"""

# ── Entity Lookup ──────────────────────────────────────────────────

FIND_ENTITY = """
MATCH (n {name: $name})
RETURN labels(n) AS labels, properties(n) AS props
LIMIT 1
"""

SEARCH_ENTITIES = """
CALL db.index.fulltext.queryNodes('entityNameIndex', $search_term)
YIELD node, score
RETURN labels(node) AS labels, properties(node) AS props, score
ORDER BY score DESC
LIMIT $limit
"""

# ── Subgraph Extraction ───────────────────────────────────────────

GET_ENTITY_NEIGHBORS = """
MATCH (n {name: $name})-[r]-(neighbor)
RETURN
    n.name AS source,
    type(r) AS relationship,
    properties(r) AS rel_props,
    labels(neighbor)[0] AS neighbor_type,
    neighbor.name AS neighbor_name,
    neighbor.description AS neighbor_desc
ORDER BY r.confidence DESC
LIMIT $limit
"""

GET_SUBGRAPH = """
MATCH path = (n {name: $name})-[*1..{depth}]-(connected)
WHERE connected <> n
UNWIND relationships(path) AS r
WITH DISTINCT startNode(r) AS from_node, r, endNode(r) AS to_node
RETURN
    from_node.name AS source,
    type(r) AS relationship,
    r.confidence AS confidence,
    to_node.name AS target,
    labels(from_node)[0] AS source_type,
    labels(to_node)[0] AS target_type
LIMIT $limit
"""

# ── Multi-hop Traversal ───────────────────────────────────────────

MULTI_HOP_QUERY = """
MATCH path = (start {name: $start_entity})-[*1..{max_hops}]-(end {name: $end_entity})
WITH path, length(path) AS hops,
     reduce(conf = 1.0, r IN relationships(path) | conf * COALESCE(r.confidence, 0.5)) AS path_confidence
ORDER BY path_confidence DESC, hops ASC
LIMIT $limit
UNWIND relationships(path) AS r
RETURN
    startNode(r).name AS from_entity,
    type(r) AS relationship,
    endNode(r).name AS to_entity,
    r.confidence AS confidence,
    hops,
    path_confidence
"""

# ── Temporal Queries ──────────────────────────────────────────────

RECENT_EVENTS = """
MATCH (e:Event)
WHERE e.date >= $since
RETURN e.name AS event, e.date AS date, e.type AS type, e.description AS description
ORDER BY e.date DESC
LIMIT $limit
"""

ENTITY_TIMELINE = """
MATCH (n {name: $name})-[r]-()
WHERE r.created_at IS NOT NULL
RETURN type(r) AS action, r.created_at AS timestamp,
       r.evidence AS context, r.confidence AS confidence
ORDER BY r.created_at DESC
LIMIT $limit
"""

# ── Relationship Patterns ────────────────────────────────────────

CONFLICT_NETWORK = """
MATCH (a)-[r:CONFLICTS_WITH]-(b)
RETURN a.name AS entity1, b.name AS entity2,
       r.confidence AS confidence, r.since AS since
ORDER BY r.confidence DESC
LIMIT $limit
"""

TRADE_NETWORK = """
MATCH (a:Country)-[r:TRADES_WITH]-(b:Country)
RETURN a.name AS country1, b.name AS country2,
       r.volume AS trade_volume, r.year AS year
LIMIT $limit
"""

ALLIANCE_MAP = """
MATCH (a)-[r:ALLIED_WITH]-(b)
RETURN a.name AS entity1, labels(a)[0] AS type1,
       b.name AS entity2, labels(b)[0] AS type2,
       r.since AS since, r.type AS alliance_type
LIMIT $limit
"""

# ── Analytics ─────────────────────────────────────────────────────

MOST_CONNECTED_ENTITIES = """
MATCH (n)
WHERE NOT n:Document AND NOT n:Chunk
WITH n, size([(n)-[]-() | 1]) AS connections
ORDER BY connections DESC
LIMIT $limit
RETURN n.name AS name, labels(n)[0] AS type, connections
"""

GRAPH_STATS = """
MATCH (n)
WITH labels(n)[0] AS label, count(n) AS count
RETURN label, count
ORDER BY count DESC
"""

RELATIONSHIP_STATS = """
MATCH ()-[r]->()
WITH type(r) AS rel_type, count(r) AS count
RETURN rel_type, count
ORDER BY count DESC
"""
