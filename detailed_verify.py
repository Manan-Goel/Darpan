from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def detailed_verify():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # 1. Total counts
            nodes = session.run("MATCH (n) RETURN count(n) AS count").single()["count"]
            rels = session.run("MATCH ()-[r]->() RETURN count(r) AS count").single()["count"]
            print(f"STATS: Nodes={nodes}, Relationships={rels}")

            # 2. Check for named entities
            entities = session.run("MATCH (n) WHERE n.name IS NOT NULL RETURN count(n) AS count").single()["count"]
            print(f"STATS: Named Entities={entities}")

            # 3. Sample relationships between entities (not Chunks)
            sample_rels = session.run("""
                MATCH (a)-[r]->(b) 
                WHERE a.name IS NOT NULL AND b.name IS NOT NULL
                RETURN a.name AS src, type(r) AS rel, b.name AS tgt 
                LIMIT 10
            """)
            print("\n--- SAMPLE ENTITY RELATIONSHIPS ---")
            for record in sample_rels:
                print(f"{record['src']} --[{record['rel']}]--> {record['tgt']}")

            # 4. Check for MENTIONED_IN links
            mentions = session.run("MATCH ()-[r:MENTIONED_IN]->() RETURN count(r) AS count").single()["count"]
            print(f"\nSTATS: MENTIONED_IN Relationships={mentions}")

        driver.close()
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    detailed_verify()
