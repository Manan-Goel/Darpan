import asyncio
from llm.client import OllamaClient

async def check_ollama():
    client = OllamaClient()
    available = await client.is_available()
    print(f"OLLAMA_AVAILABLE:{available}")

if __name__ == "__main__":
    asyncio.run(check_ollama())
