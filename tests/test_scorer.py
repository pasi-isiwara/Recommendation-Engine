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
            "id": "prod_006",
            "relevance": 0.10,
            "supplier_id": "sup_beta"
        }
    ]
    ranked = scorer.score_and_rank(mock_results)
    assert len(ranked) == 0, "Product should be dropped due to low relevance"

def test_scoring_logic(scorer):
    # Relevance is above threshold
    mock_results = [
        {
            "id": "prod_001",  # Hero product, Platinum supplier, High GA metrics
            "relevance": 0.90,
            "supplier_id": "sup_alpha" # Platinum
        },
        {
            "id": "prod_004",  # Non-hero, Silver supplier, High GA
            "relevance": 0.85,
            "supplier_id": "sup_gamma" # Silver
        }
    ]
    
    ranked = scorer.score_and_rank(mock_results)
    assert len(ranked) == 2
    
    # prod_001 should rank higher due to hero and supplier tier boosts
    assert ranked[0]["id"] == "prod_001"
    assert ranked[1]["id"] == "prod_004"
    
    # Check breakdown format
    assert "score_breakdown" in ranked[0]
    assert "final_score" in ranked[0]["score_breakdown"]
    assert "components" in ranked[0]["score_breakdown"]
    assert "relevance" in ranked[0]["score_breakdown"]["components"]
