import asyncio
import json
from retrieval.graph_search import GraphSearch

async def test_mekong_delta():
    search = GraphSearch()
    
    # 1. Check if "Mekong Delta" exists and has neighbors
    print("Testing /api/graph/Mekong Delta...")
    results = await search.get_subgraph("Mekong Delta", depth=1, limit=10)
    
    nodes = {}
    links = []
    
    # Manually check if the entity exists even if no results
    # (The actual app code does this in HybridRetriever, but let's see results here)
    if not results:
        print("No results returned for Mekong Delta!")
    
    for r in results:
        src = r.get("source", "")
        tgt = r.get("target", "")
        if src and src not in nodes:
            nodes[src] = {"id": src, "type": r.get("source_type", "Entity")}
        if tgt and tgt not in nodes:
            nodes[tgt] = {"id": tgt, "type": r.get("target_type", "Entity")}
        if src and tgt:
            links.append({
                "source": src,
                "target": tgt,
                "relationship": r.get("relationship", ""),
                "confidence": r.get("confidence", 0.5),
            })

    api_response = {
        "entity": "Mekong Delta",
        "nodes": list(nodes.values()),
        "links": links,
    }
    
    print("\n--- API RESPONSE FOR Mekong Delta ---")
    print(f"Nodes Found: {len(api_response['nodes'])}")
    print(f"Links Found: {len(api_response['links'])}")
    print(json.dumps(api_response, indent=2))

if __name__ == "__main__":
    asyncio.run(test_mekong_delta())
