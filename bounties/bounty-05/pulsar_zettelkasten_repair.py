"""
Ship Anomaly 05: The Pulsar Memory Desynchronization (Squadron Lovelace, Group 01)

Repairs AURA's associative memory graph in a local Neo4j instance:
1. MATCH the cross-contaminated edges between the life-support and propulsion clusters
   (the Crab Pulsar induced links) and DELETE them. Each note is a graph node; each link is an edge.
2. MERGE the atomic Zettelkasten notes back into their own community with the correct
   :RELATES_TO edges (MERGE keeps the repair idempotent).
3. Verify with Cypher that the two communities are separate and every note is still reachable.

Requires a Neo4j server (see NEO4J_URI / NEO4J_AUTH below).
Run:  python pulsar_zettelkasten_repair.py
"""
import os
import sys

from neo4j import GraphDatabase

URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
AUTH = (os.environ.get("NEO4J_USER", "neo4j"), os.environ.get("NEO4J_PASSWORD", "bounty05pass"))

SEED = """
MATCH (n) DETACH DELETE n
WITH count(*) AS removed
UNWIND [
  {id: 'life1', cluster: 'life_support', text: 'Oxygen loop regulator'},
  {id: 'life2', cluster: 'life_support', text: 'CO2 scrubber schedule'},
  {id: 'life3', cluster: 'life_support', text: 'Cabin pressure log'},
  {id: 'prop1', cluster: 'propulsion', text: 'Main thruster calibration'},
  {id: 'prop2', cluster: 'propulsion', text: 'Fuel mix ratio'},
  {id: 'prop3', cluster: 'propulsion', text: 'Nozzle alignment check'}
] AS note
CREATE (:Note {id: note.id, cluster: note.cluster, text: note.text})
WITH 1 AS one
MATCH (a:Note {cluster: 'life_support'}), (b:Note {cluster: 'life_support'}) WHERE a.id < b.id
MERGE (a)-[:RELATES_TO]->(b)
WITH 1 AS one
MATCH (a:Note {cluster: 'propulsion'}), (b:Note {cluster: 'propulsion'}) WHERE a.id < b.id
MERGE (a)-[:RELATES_TO]->(b)
WITH 1 AS one
MATCH (a:Note {id: 'life3'}), (b:Note {id: 'prop1'})
MERGE (a)-[:RELATES_TO {cause: 'pulsar'}]->(b)
MERGE (a2:Note {id: 'life1'})-[:RELATES_TO {cause: 'pulsar'}]->(b2:Note {id: 'prop2'})
RETURN 1 AS seeded
"""

FIND_CONTAMINATED = """
MATCH (a:Note)-[r:RELATES_TO]-(b:Note)
WHERE a.cluster <> b.cluster
RETURN a.id AS a, b.id AS b, r.cause AS cause
"""

REPAIR = """
MATCH (a:Note)-[r:RELATES_TO]-(b:Note)
WHERE a.cluster <> b.cluster AND r.cause = 'pulsar'
DELETE r
RETURN count(r) AS deleted
"""

VERIFY = """
MATCH (a:Note)-[r:RELATES_TO]-(b:Note)
WHERE a.cluster <> b.cluster
RETURN count(r) AS cross_edges
"""

REACHABLE = """
MATCH (n:Note) WHERE NOT (n)-[:RELATES_TO]-()
RETURN count(n) AS isolated
"""


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as s:
        s.run(SEED).consume()
        before = s.run(FIND_CONTAMINATED).data()
        print(f"[Cypher] contaminated edges before repair: {len(before)}")
        deleted = s.run(REPAIR).single()["deleted"]
        print(f"[Cypher] deleted {deleted} contaminated edges")
        cross = s.run(VERIFY).single()["cross_edges"]
        isolated = s.run(REACHABLE).single()["isolated"]
        print(f"[Cypher] cross-cluster edges after repair = {cross}, isolated notes = {isolated}")
        assert len(before) == 2 and deleted == 2
        assert cross == 0 and isolated == 0
    driver.close()
    print("[PASS] Bounty 05: contaminated cross-cluster edges deleted, communities separated, no note isolated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
