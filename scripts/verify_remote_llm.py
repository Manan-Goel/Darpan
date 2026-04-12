import asyncio
import sys
import os
from pathlib import Path

# Fix path to import from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm.client import OllamaClient
from config.settings import settings

async def verify_llm():
    print("--- Darpan Remote LLM Verification ---")
    print(f"Target URL: {settings.ollama_base_url}")
    print(f"Target Model: {settings.ollama_model}")
    
    client = OllamaClient()
    
    # 1. Check Availability
    print("\n1. Pinging Ollama Server...")
    available = await client.is_available()
    if not available:
        print("FAILED: Ollama server or model not found.")
        print("Check list:")
        print("  - Is OLLAMA_HOST=0.0.0.0 set on EC2?")
        print("  - Is AWS Security Group Port 11434 open?")
        print("  - Did you run 'ollama run llama3' on the server?")
        return

    print("SUCCESS: Remote Ollama is available!")

    # 2. Test Generation
    print("\n2. Testing basic generation...")
    try:
        response = await client.generate("Identify this project: 'Darpan is a global ontology engine'. Answer in 10 words.")
        print(f"Response: {response}")
    except Exception as e:
        print(f"FAILED: Generation error: {e}")
        return

    # 3. Test JSON Extraction
    print("\n3. Testing structured JSON extraction...")
    try:
        json_resp = await client.generate_json(
            prompt="Extract entities from: 'India and the USA are partners'.",
            system="Return a JSON list of strings."
        )
        print(f"JSON Response: {json_resp}")
        if isinstance(json_resp, list) and len(json_resp) >= 2:
            print("SUCCESS: JSON extraction is working perfectly.")
        else:
            print(f"WARNING: JSON format unexpected: {type(json_resp)}")
    except Exception as e:
        print(f"FAILED: JSON extraction error: {e}")

if __name__ == "__main__":
    asyncio.run(verify_llm())
