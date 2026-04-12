from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def check_entity_rels():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # Query relationships where BOTH nodes have a name
            res = session.run("MATCH (a)-[r]->(b) WHERE a.name IS NOT NULL AND b.name IS NOT NULL RETURN a.name AS src, type(r) AS rel, b.name AS tgt LIMIT 20")
            print("--- ENTITY-TO-ENTITY RELATIONSHIPS ---")
            for record in res:
                print(f"{record['src']} -[{record['rel']}]-> {record['tgt']}")
        driver.close()
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    check_entity_rels()
