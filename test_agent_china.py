import asyncio
import json
from orchestration.agent import DarpanAgent

async def test_china_query():
    agent = DarpanAgent()
    query = "How is China competing with the US and EU?"
    print(f"QUERY: {query}")
    
    result = await agent.query(query)
    
    print("\n--- AGENT RESPONSE ---")
    print(f"Graph Data Nodes: {len(result['graph_data']['nodes'])}")
    print(f"Graph Data Links: {len(result['graph_data']['links'])}")
    
    if result['graph_data']['nodes']:
        print("\n--- SAMPLE NODES ---")
        for node in result['graph_data']['nodes'][:5]:
            print(node)
            
    if result['graph_data']['links']:
        print("\n--- SAMPLE LINKS ---")
        for link in result['graph_data']['links'][:5]:
            print(link)

if __name__ == "__main__":
    asyncio.run(test_china_query())
