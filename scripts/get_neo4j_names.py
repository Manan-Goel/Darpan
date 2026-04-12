import asyncio
from storage.neo4j_store import Neo4jStore

async def main():
    store = Neo4jStore()
    results = await store.execute_read("MATCH (n) RETURN n.name as name LIMIT 20")
    names = [r["name"] for r in results]
    print("Nodes:", names)
    await store.close()

if __name__ == "__main__":
    asyncio.run(main())
