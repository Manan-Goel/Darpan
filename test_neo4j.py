from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USER = "neo4j"
PASSWORD = "darpan_password"

def test_db():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        with driver.session() as session:
            # Check indices
            indexes = session.run("SHOW INDEXES YIELD name, type")
            print("--- INDEXES ---")
            for record in indexes:
                print(f"{record['name']} : {record['type']}")
            
            # Node and relationship counts
            node_count = session.run("MATCH (n) RETURN count(n) AS count").single()["count"]
            rel_count = session.run("MATCH ()-[r]->() RETURN count(r) AS count").single()["count"]
            print(f"\n--- DATABASE STATS ---")
            print(f"Total Nodes: {node_count}")
            print(f"Total Relationships: {rel_count}")
            
            # Fetch a sample relationship
            rels = session.run("MATCH (a)-[r]->(b) RETURN a.name AS src, type(r) AS rel, b.name AS tgt LIMIT 3")
            print("\n--- SAMPLE RELATIONSHIPS ---")
            for record in rels:
                print(f"{record['src']} -[{record['rel']}]-> {record['tgt']}")
                
            # Test fulltext index search
            try:
                search = session.run("CALL db.index.fulltext.queryNodes('entityNameIndex', 'technology') YIELD node RETURN node.name AS name LIMIT 3")
                print("\n--- FULLTEXT SEARCH RESULT FOR 'technology' ---")
                for record in search:
                    print(record["name"])
            except Exception as e:
                print("\n--- FULLTEXT SEARCH FAILED ---")
                print(e)
                
        driver.close()
    except Exception as e:
        print("Failed to connect to Neo4j:", e)

if __name__ == "__main__":
    test_db()
