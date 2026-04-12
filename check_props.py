from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def check_name_property():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # Check how many nodes have 'name' property
            res = session.run("MATCH (n) WHERE n.name IS NOT NULL RETURN count(n) AS count").single()["count"]
            print(f"NODES_WITH_NAME:{res}")
            
            # Check how many nodes have 'id' property (might be using 'id' instead of 'name')
            res = session.run("MATCH (n) WHERE n.id IS NOT NULL RETURN count(n) AS count").single()["count"]
            print(f"NODES_WITH_ID:{res}")
            
            # List all property keys in the database
            res = session.run("CALL db.propertyKeys() YIELD propertyKey RETURN propertyKey")
            print("\n--- PROPERTY KEYS ---")
            for record in res:
                print(record["propertyKey"])
        driver.close()
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    check_name_property()
