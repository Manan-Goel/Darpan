from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def list_names_and_rels():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # List all node names
            res = session.run("MATCH (n) WHERE n.name IS NOT NULL RETURN n.name AS name LIMIT 50")
            print("--- NODE NAMES ---")
            names = [record["name"] for record in res]
            for name in names:
                print(name)
            
            # List all relationship types
            res = session.run("MATCH ()-[r]->() RETURN DISTINCT type(r) AS type")
            print("\n--- RELATIONSHIP TYPES ---")
            for record in res:
                print(record["type"])
        driver.close()
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    list_names_and_rels()
