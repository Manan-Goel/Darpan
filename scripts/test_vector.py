import logging
import sys
from storage.vector_store import VectorStore
from llm.summarizer import EmbeddingGenerator

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])

def main():
    store = VectorStore()
    store._ensure_index()
    print(f"FAISS Total Vectors loaded: {store._index.ntotal if store._index else 0}")
    print(f"Metadata Documents loaded: {len(store._documents)}")
    
    if store._index and store._index.ntotal > 0:
        embedder = EmbeddingGenerator()
        query = "What is the relationship between the United States and China regarding trade?"
        emb = embedder.embed_single(query)
        results = store.search(emb, top_k=2)
        print(f"Found {len(results)} search results.")
        if results:
            print(f"Top match score: {results[0]['score']}")

if __name__ == "__main__":
    main()
