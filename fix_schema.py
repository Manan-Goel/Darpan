import asyncio
import logging
import sys
from graph.schema import initialize_schema

logging.basicConfig(level=logging.INFO, stream=sys.stdout)

if __name__ == "__main__":
    asyncio.run(initialize_schema())
