# Configuration for Recommendation Ranking Engine

WEIGHTS = {
    "relevance": 0.50,
    "hero": 0.20,
    "supplier": 0.15,
    "popularity": 0.15
}

# Threshold below which products are considered irrelevant and dropped before scoring
RELEVANCE_THRESHOLD = 0.50

SUPPLIER_TIER_SCORES = {
    "platinum": 1.0,
    "gold": 0.75,
    "silver": 0.5,
    "standard": 0.25
}

# Max values for normalization of GA metrics
MAX_PAGE_VIEWS = 3000
MAX_CONVERSIONS = 500
