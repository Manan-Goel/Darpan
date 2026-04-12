import asyncio
from orchestration.agent import DarpanAgent
from retrieval.hybrid import HybridRetriever
from unittest.mock import MagicMock

async def verify_logic():
    agent = DarpanAgent()
    
    # 1. Test _format_graph_for_viz with dummy data
    dummy_results = [
        {"name": "India", "type": "Country"},
        {"source": "India", "neighbor_name": "China", "relationship": "TRADES_WITH", "source_type": "Country", "neighbor_type": "Country"},
        {"source": "India", "neighbor_name": None, "relationship": "MENTIONED_IN"} # Should add India but skip link
    ]
    
    formatted = agent._format_graph_for_viz(dummy_results)
    print("--- FORMATTED GRAPH DATA ---")
    print(f"Nodes: {len(formatted['nodes'])}")
    print(f"Links: {len(formatted['links'])}")
    print("Nodes list:", [n['id'] for n in formatted['nodes']])
    
    # 2. Verify graph_data initialization in query (mocking retrieval)
    agent.hybrid.retrieve = MagicMock(side_effect=Exception("Simulated Failure"))
    result = await agent.query("test query")
    print("\n--- AGENT RESPONSE ON FAILURE ---")
    print(f"Graph Data type: {type(result['graph_data'])}")
    print(f"Graph Data keys: {result['graph_data'].keys()}")

if __name__ == "__main__":
    asyncio.run(verify_logic())
