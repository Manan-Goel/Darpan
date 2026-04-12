import asyncio
import json
from retrieval.graph_search import GraphSearch

async def test_vietnam():
    search = GraphSearch()
    
    # 1. Check if "Vietnam" exists and has neighbors
    print("Testing /api/graph/Vietnam...")
    results = await search.get_subgraph("Vietnam", depth=1, limit=10)
    
    nodes = {}
    links = []
    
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
        "entity": "Vietnam",
        "nodes": list(nodes.values()),
        "links": links,
    }
    
    print("\n--- API RESPONSE FOR Vietnam ---")
    print(f"Nodes Found: {len(api_response['nodes'])}")
    print(f"Links Found: {len(api_response['links'])}")
    print(json.dumps(api_response, indent=2))

if __name__ == "__main__":
    asyncio.run(test_vietnam())
