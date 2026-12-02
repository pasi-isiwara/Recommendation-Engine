# Configuration for Recommendation Ranking Engine

WEIGHTS = {
    "relevance": 0.50,
    "hero": 0.20,
    "supplier": 0.15,
    "popularity": 0.15
}

# Threshold below which products are considered irrelevant and dropped before scoring
RELEVANCE_THRESHOLD = 0.50

# Supplier levels: A is the highest, C the lowest
SUPPLIER_TIER_SCORES = {
    "A": 1.0,
    "B": 0.6,
    "C": 0.3
}

# Level assumed when a supplier is unknown or unlisted
DEFAULT_SUPPLIER_TIER = "C"

# Max values for normalization of GA metrics
MAX_PAGE_VIEWS = 3000
MAX_CONVERSIONS = 500
