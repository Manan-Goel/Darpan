import httpx
import asyncio

async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/query",
            json={"query": "technology and geopolitics", "top_k": 8},
            timeout=30.0
        )
        print("Status code:", response.status_code)
        data = response.json()
        print("Error:", data.get("error"))
        print("Graph Data Nodes:", len(data.get("graph_data", {}).get("nodes", [])))
        print("Graph Data Links:", len(data.get("graph_data", {}).get("links", [])))
        if data.get("graph_data", {}).get("nodes", []):
            print("Sample Node:", data["graph_data"]["nodes"][0])
        else:
            print("Graph data is empty!")

if __name__ == "__main__":
    asyncio.run(main())
