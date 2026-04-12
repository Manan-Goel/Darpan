import pytest
from graph.resolver import EntityResolver

def test_entity_resolution_similarity():
    # Test the static cosine similarity function
    a = [1.0, 0.0, 0.0]
    b = [1.0, 0.0, 0.0]
    c = [0.0, 1.0, 0.0]
    
    assert EntityResolver._cosine_similarity(a, b) == 1.0
    assert EntityResolver._cosine_similarity(a, c) == 0.0
