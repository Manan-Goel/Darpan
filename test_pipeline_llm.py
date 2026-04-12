import asyncio
from llm.client import OllamaClient
from llm.extractor import EntityRelationshipExtractor

async def main():
    print("Testing Local LLM Connection...")
    client = OllamaClient()
    avail = await client.is_available()
    print(f"Ollama Available: {avail}")
    if not avail:
        print("Cannot reach localhost:11434")
        return
    
    print("Sending ping query...")
    text = await client.generate("Please reply with precisely these words: 'LLM IS RESPONDING'", temperature=0.0)
    print(f"Raw Output: {text.strip()}")

    print("Testing Extractor Component...")
    extractor = EntityRelationshipExtractor(llm_client=client)
    res = await extractor.extract("OpenAI announced a new artificial intelligence model in San Francisco today.", "chunk_1")
    print(f"Entities Found: {[e.name for e in res.entities]}")
    print(f"Relationships Found: {len(res.triples)}")
    print("Pipeline extraction test complete!")

if __name__ == "__main__":
    asyncio.run(main())
