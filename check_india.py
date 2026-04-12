from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def check_india_rels():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # Query relationships for "India"
            res = session.run("MATCH (n {name: 'India'})-[r]-(neighbor) RETURN n.name AS src, type(r) AS rel, neighbor.name AS tgt")
            print("--- INDIA RELATIONSHIPS ---")
            for record in res:
                print(f"{record['src']} -[{record['rel']}]-> {record['tgt']}")
        driver.close()
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    check_india_rels()
