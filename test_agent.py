import asyncio
import json
from orchestration.agent import DarpanAgent

async def test_agent_query():
    agent = DarpanAgent()
    query = "What is the impact of the Middle East conflict on India?"
    print(f"QUERY: {query}")
    
    result = await agent.query(query)
    
    print("\n--- AGENT RESPONSE ---")
    print(f"Answer snippet: {result['answer'][:200]}...")
    print(f"Confidence: {result['confidence']}")
    print(f"Graph Data Nodes: {len(result['graph_data']['nodes'])}")
    print(f"Graph Data Links: {len(result['graph_data']['links'])}")
    
    if result['graph_data']['nodes']:
        print("\n--- SAMPLE NODES ---")
        for node in result['graph_data']['nodes'][:3]:
            print(node)
            
    if result['graph_data']['links']:
        print("\n--- SAMPLE LINKS ---")
        for link in result['graph_data']['links'][:3]:
            print(link)

if __name__ == "__main__":
    asyncio.run(test_agent_query())
