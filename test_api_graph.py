import asyncio
import json
from retrieval.graph_search import GraphSearch

async def test_api_logic():
    search = GraphSearch()
    
    # Test for "China"
    print("Testing /api/graph/China...")
    results = await search.get_subgraph("China", depth=1, limit=10)
    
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
        "entity": "China",
        "nodes": list(nodes.values()),
        "links": links,
    }
    
    print("\n--- API RESPONSE MOCK (China) ---")
    print(f"Nodes Found: {len(api_response['nodes'])}")
    print(f"Links Found: {len(api_response['links'])}")
    print(json.dumps(api_response, indent=2))

    # Test for "India" (known isolated node except for Chunk links)
    print("\nTesting /api/graph/India...")
    results_india = await search.get_subgraph("India", depth=1, limit=10)
    print(f"Sub-graph results for India: {len(results_india)}")

if __name__ == "__main__":
    asyncio.run(test_api_logic())
