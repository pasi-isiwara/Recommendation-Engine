from fastapi import FastAPI
from .scorer import Scorer, load_json
from typing import List, Dict, Any

app = FastAPI(title="Recommendation Ranking Engine POC")
scorer = Scorer()

@app.get("/")
def read_root():
    return {"message": "Recommendation Ranking Engine API is running. Try /search"}

@app.get("/search")
def search(query: str = "example"):
    """
    Simulates a search endpoint.
    1. Fetches top 20 mock results from vector DB.
    2. Passes them to the Scorer to compute weighted scores.
    3. Returns top 5 ranked results.
    """
    # 1. Mock fetch from Vector DB
    mock_vector_results = load_json('data/mock_vector_db.json')
    
    # 2. Score and Rank
    ranked_results = scorer.score_and_rank(mock_vector_results)
    
    # 3. Return top 5
    return {
        "query": query,
        "results": ranked_results[:5]
    }
