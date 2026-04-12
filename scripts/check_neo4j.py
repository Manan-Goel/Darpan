import asyncio
import sys
import logging
from storage.neo4j_store import Neo4jStore
from retrieval.graph_search import GraphSearch

async def main():
    store = Neo4jStore()
    if not await store.is_available():
        print("Neo4j is offline.")
        return
        
    stats = await store.get_stats()
    print(f"Neo4j Nodes: {stats['nodes']}")
    print(f"Neo4j Relationships: {stats['relationships']}")
    
    if stats['nodes'] == 0:
        print("THE GRAPH IS EMPTY. User must run pipeline without skip-llm flag or trigger the orchestrator extraction.")
    else:
        search = GraphSearch(neo4j_store=store)
        res = await search.search_entities("test", limit=5)
        print(f"Search returning {len(res)} results.")
        
    await store.close()

if __name__ == "__main__":
    asyncio.run(main())
