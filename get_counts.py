from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def get_counts():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            node_count = session.run("MATCH (n) RETURN count(n) AS count").single()["count"]
            rel_count = session.run("MATCH ()-[r]->() RETURN count(r) AS count").single()["count"]
            print(f"NODE_COUNT:{node_count}")
            print(f"REL_COUNT:{rel_count}")
            
            # Fetch sample nodes
            nodes = session.run("MATCH (n) RETURN labels(n) AS labels, properties(n) AS props LIMIT 5")
            print("\n--- SAMPLE NODES ---")
            for record in nodes:
                print(f"Labels: {record['labels']}, Props: {record['props']}")
        driver.close()
    except Exception as e:
        print(f"ERROR:{e}")

if __name__ == "__main__":
    get_counts()
