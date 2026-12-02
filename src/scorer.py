import json
import os
from typing import List, Dict, Any
from .config import WEIGHTS, RELEVANCE_THRESHOLD, SUPPLIER_TIER_SCORES, DEFAULT_SUPPLIER_TIER, MAX_PAGE_VIEWS, MAX_CONVERSIONS

def load_json(filepath: str) -> Any:
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    full_path = os.path.join(base_path, filepath)
    try:
        with open(full_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

class Scorer:
    def __init__(self):
        # Load mock data
        self.hero_products = set(load_json('data/hero_products.json'))
        
        suppliers_data = load_json('data/suppliers.json')
        self.suppliers = {s['id']: s['tier'] for s in suppliers_data}
        
        ga_data = load_json('data/ga_metrics.json')
        self.ga_metrics = {item['product_id']: item for item in ga_data}

    def _get_hero_score(self, product_id: str) -> float:
        return 1.0 if product_id in self.hero_products else 0.0

    def _get_supplier_score(self, supplier_id: str) -> float:
        tier = self.suppliers.get(supplier_id, DEFAULT_SUPPLIER_TIER)
        return SUPPLIER_TIER_SCORES.get(tier, SUPPLIER_TIER_SCORES[DEFAULT_SUPPLIER_TIER])

    def _get_popularity_score(self, product_id: str) -> float:
        metrics = self.ga_metrics.get(product_id)
        if not metrics:
            return 0.0
            
        # Simple normalization: (views/max_views) * 0.4 + (conv/max_conv) * 0.6
        views_score = min(metrics.get("page_views", 0) / MAX_PAGE_VIEWS, 1.0)
        conv_score = min(metrics.get("conversions", 0) / MAX_CONVERSIONS, 1.0)
        
        return (views_score * 0.4) + (conv_score * 0.6)

    def score_and_rank(self, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        ranked_results = []
        
        for product in search_results:
            relevance = product.get("relevance", 0.0)
            
            # 1. Relevance comes first - drop irrelevant products
            if relevance < RELEVANCE_THRESHOLD:
                continue
                
            product_id = product.get("id")
            supplier_id = product.get("supplier_id")
            
            # Calculate component scores (normalized 0 to 1)
            hero_score = self._get_hero_score(product_id)
            supplier_score = self._get_supplier_score(supplier_id)
            popularity_score = self._get_popularity_score(product_id)
            
            # Calculate weighted final score
            final_score = (
                (relevance * WEIGHTS["relevance"]) +
                (hero_score * WEIGHTS["hero"]) +
                (supplier_score * WEIGHTS["supplier"]) +
                (popularity_score * WEIGHTS["popularity"])
            )
            
            score_breakdown = {
                "final_score": round(final_score, 4),
                "components": {
                    "relevance": {"raw": relevance, "weighted": round(relevance * WEIGHTS["relevance"], 4)},
                    "hero": {"raw": hero_score, "weighted": round(hero_score * WEIGHTS["hero"], 4)},
                    "supplier": {"raw": supplier_score, "weighted": round(supplier_score * WEIGHTS["supplier"], 4)},
                    "popularity": {"raw": round(popularity_score, 4), "weighted": round(popularity_score * WEIGHTS["popularity"], 4)}
                }
            }
            
            ranked_results.append({
                "id": product_id,
                "score_breakdown": score_breakdown
            })
            
        # Sort by final score descending
        ranked_results.sort(key=lambda x: x["score_breakdown"]["final_score"], reverse=True)
        return ranked_results
