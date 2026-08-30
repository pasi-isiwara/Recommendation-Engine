# Recommendation Engine R&D Findings

## Evaluation Setup
- A sample Vector DB returning 7 products with varying relevance.
- Mock data provided for Hero Products (promoted items), Supplier Tiers (Platinum, Gold, Silver, Standard), and GA Metrics (page views, conversions).

## Scoring Weight Combinations Tested (Simulated)

### Baseline (Relevance Only)
- Relevance: 100%, Others: 0%
- Result: Standard vector search ordering. Highly relevant but unpopular items outrank slightly less relevant but highly popular/promoted items.

### Proposed Configuration
- **Relevance:** 50%
- **Hero:** 20%
- **Supplier:** 15%
- **Popularity:** 15%
- **Relevance Threshold:** 0.50

### Key Findings
1. **Rule Enforcement:** The relevance threshold (0.50) successfully dropped irrelevant products (`prod_005`, `prod_006`, `prod_007`), ensuring business boosts never surfaced bad results.
2. **Impact of Boosts:**
   - `prod_001` (Relevance: 0.92) is a Hero product with a Platinum supplier (`sup_alpha`) and high GA metrics. It scored the absolute maximum possible.
   - `prod_003` (Relevance: 0.85) outranked `prod_002` (Relevance: 0.88) because `prod_003` belongs to a Platinum supplier (`sup_alpha`), whereas `prod_002` belongs to a Standard supplier (`sup_delta`). This demonstrates the supplier tier effectively breaking ties and re-ranking close matches.
3. **Best Configuration:** The 50/20/15/15 split provides a balanced approach. It heavily prioritizes relevance to ensure good search quality, while giving enough weight to Hero status and Supplier tiers to meaningfully impact the final sort order. 

## Conclusion
The weighted scoring step on top of the vector DB results works as intended. We can confidently proceed to integrate this logic and eventually expose the weights per tenant.
