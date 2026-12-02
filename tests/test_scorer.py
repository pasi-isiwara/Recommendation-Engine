import pytest
from src.scorer import Scorer
from src.config import RELEVANCE_THRESHOLD, WEIGHTS

@pytest.fixture
def scorer():
    return Scorer()

def test_irrelevant_products_dropped(scorer):
    # Relevance is below threshold
    mock_results = [
        {
            "id": "tour_006",
            "relevance": 0.10,
            "supplier_id": "sup_ceylontravels"
        }
    ]
    ranked = scorer.score_and_rank(mock_results)
    assert len(ranked) == 0, "Product should be dropped due to low relevance"

def test_scoring_logic(scorer):
    # Relevance is above threshold
    mock_results = [
        {
            "id": "tour_001",  # Hero tour, Level A operator, High GA metrics
            "relevance": 0.90,
            "supplier_id": "sup_booklanka" # Level A
        },
        {
            "id": "tour_004",  # Non-hero, Level C operator, High GA
            "relevance": 0.85,
            "supplier_id": "sup_mahathun" # Level C
        }
    ]
    
    ranked = scorer.score_and_rank(mock_results)
    assert len(ranked) == 2
    
    # tour_001 should rank higher due to hero and supplier level boosts
    assert ranked[0]["id"] == "tour_001"
    assert ranked[1]["id"] == "tour_004"
    
    # Check breakdown format
    assert "score_breakdown" in ranked[0]
    assert "final_score" in ranked[0]["score_breakdown"]
    assert "components" in ranked[0]["score_breakdown"]
    assert "relevance" in ranked[0]["score_breakdown"]["components"]
