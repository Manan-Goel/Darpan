from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def check_nodes():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # Query and print the full properties of some nodes
            result = session.run("MATCH (n) RETURN labels(n) AS labels, n AS node LIMIT 5")
            print("--- NODE DETAILS ---")
            for record in result:
                labels = record["labels"]
                node = record["node"]
                print(f"Labels: {labels}")
                print(f"Properties: {dict(node)}")
                print("-" * 20)
        driver.close()
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    check_nodes()
