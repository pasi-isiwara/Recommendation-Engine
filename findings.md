# Recommendation Engine R&D Findings

Run against the 40-product sample dataset on 23 Nov 2026. All numbers below are
actual output from `src/scorer.py`, not estimates.

## Evaluation Setup

- **Products** — 40 Sri Lankan tours across eight categories, from `data/mock_vector_db.json`.
  Relevance scores are pre-baked to simulate one query, roughly *"wildlife safari"*:
  wildlife tours land at 0.69–0.94, food and city tours at 0.09–0.18.
- **Hero products** — 6 promoted ids (`tour_001`, `005`, `012`, `015`, `024`, `030`),
  deliberately spread across the relevance range so the hero boost can be observed
  both above and below the gate.
- **Suppliers** — 6 operators: Booklanka and Lakpura (tier A), Travel Lanka and
  Ceylon Travels (B), Mahathun Travels and Appuhami Trips (C).
- **GA metrics** — page views 110–3,000 and conversions 4–500 per product.

Of the 40 products, **26 are dropped by the relevance gate and 14 are scored**.

## Weight Combinations Tested

Each configuration was run against the same 40 products with the 0.50 relevance
threshold held constant.

### Baseline — relevance only (100/0/0/0)

| # | Score | Product |
| --- | --- | --- |
| 1 | 0.9400 | Yala National Park Full Day Safari |
| 2 | 0.9200 | Yala Block 5 Sunrise Leopard Safari |
| 3 | 0.8800 | Udawalawe Elephant Safari (Half Day) |
| 4 | 0.8500 | Minneriya Elephant Gathering Jeep Safari |
| 5 | 0.8100 | Kumana National Park Birdwatching Safari |

Pure vector ordering. Every top-5 slot goes to a wildlife tour, but three of the
five come from tier C suppliers or have near-zero bookings.

### Proposed — 50/20/15/15

| # | Score | Product |
| --- | --- | --- |
| 1 | 0.9588 | Yala National Park Full Day Safari |
| 2 | 0.8254 | Mirissa Blue Whale Watching Cruise |
| 3 | 0.7001 | Yala Block 5 Sunrise Leopard Safari |
| 4 | 0.6173 | Knuckles Range Cloud Forest Trek |
| 5 | 0.6000 | Wilpattu Leopard Tracking Safari |

Four of five slots change. Only the #1 result survives from the baseline.

### Relevance-heavy — 70/10/10/10

| # | Score | Product |
| --- | --- | --- |
| 1 | 0.9505 | Yala National Park Full Day Safari |
| 2 | 0.8041 | Yala Block 5 Sunrise Leopard Safari |
| 3 | 0.7699 | Mirissa Blue Whale Watching Cruise |
| 4 | 0.7033 | Minneriya Elephant Gathering Jeep Safari |
| 5 | 0.6734 | Kumana National Park Birdwatching Safari |

Closest to the baseline — four of five slots match it. Business signals act only
as tie-breakers between products already close on relevance. Mirissa still climbs
to #3, so even at 10% a hero flag plus tier A plus strong GA is worth something.

### Business-heavy — 40/25/20/15

| # | Score | Product |
| --- | --- | --- |
| 1 | 0.9648 | Yala National Park Full Day Safari |
| 2 | 0.8564 | Mirissa Blue Whale Watching Cruise |
| 3 | 0.6653 | Knuckles Range Cloud Forest Trek |
| 4 | 0.6581 | Yala Block 5 Sunrise Leopard Safari |
| 5 | 0.5580 | Wilpattu Leopard Tracking Safari |

Knuckles (relevance 0.52) overtakes Yala Block 5 (relevance 0.92). At this weighting
a product that barely clears the gate can outrank a near-perfect match, which is
past the point most people would defend as a search result.

## Key Findings

### 1. The relevance gate holds

The 0.50 threshold is applied *before* any boost — a `continue` at the top of the
scoring loop, not a filter on the final score. Three products prove the rule, each
of which a post-hoc threshold would have let through:

| Product | Relevance | Boosts it carries |
| --- | --- | --- |
| `tour_024` Sigiriya Rock Fortress Climb | 0.28 | Hero, tier A, 2,900 views / 470 conversions |
| `tour_021` Kandy–Ella Scenic Train | 0.30 | Tier A, 2,400 views / 380 conversions |
| `tour_030` Unawatuna Beach Day | 0.20 | Hero, tier B |

Sigiriya is the second-best-converting product in the catalogue and is both hero
and tier A — 0.35 of boost before relevance is even counted. It never reaches the
scorer. No weight configuration can change that, which is the structural guarantee
the R&D set out to prove. Covered by `tests/test_scorer.py`.

### 2. Supplier level breaks ties between close matches

`tour_003` Minneriya (relevance 0.85, tier A Lakpura, score 0.5875) outranks
`tour_002` Udawalawe (relevance 0.88, tier C Appuhami, score 0.5138). A 0.03
relevance deficit is overturned by the tier gap — 0.15 versus 0.045 from the
supplier component. This is the boost working at the scale it was designed for.

### 3. Popularity can outweigh a meaningful relevance gap

`tour_004` Wilpattu (relevance 0.72) reaches #5 ahead of Minneriya (0.85). It is
the catalogue bestseller — 3,000 views and 500 conversions, the only product to
max out the popularity scale at 1.00 — and sits with a tier B supplier. Popularity
plus supplier contributes 0.24, clearing a 0.13 relevance gap.

### 4. The hero flag is the strongest single lever, and the riskiest

`tour_012` Mirissa climbs from 9th on relevance (0.69) to #2 overall. `tour_015`
Knuckles reaches #4 on a relevance of 0.52 — barely above the gate — with almost
no GA support (0.05 popularity). Both climbs come mostly from the hero flag plus
tier A.

Knuckles is the case to watch. It is the weakest result the proposed weighting
produces, and it is also the one most sensitive to the weights: at 70/10/10/10 it
falls out of the top 5 entirely, at 40/25/20/15 it climbs to #3. If the business
objects to any single outcome in the proposed ranking, this is likely to be it.

## Recommended Configuration

**50/20/15/15, relevance threshold 0.50.**

Relevance holds an absolute majority, so no combination of the other three signals
can outvote it. 70/10/10/10 was too timid — the business signals barely move the
ordering, and the exercise is hard to justify. 40/25/20/15 lets a 0.52 match
outrank a 0.92 match, which is past defensible.

The caveat is that these weights are judgement, not optimisation. There is no click
or booking data to tune against yet, so 50/20/15/15 is a defensible starting point
rather than a proven optimum. Validating it against real behavioural data is the
first thing to do once this is integrated.

## Known Limitations

1. **GA ceilings are hardcoded.** `MAX_PAGE_VIEWS = 3000` and `MAX_CONVERSIONS = 500`
   are fitted to this sample. On a real catalogue most products would clip to 1.0 and
   popularity would stop discriminating entirely. Percentile normalisation against the
   live distribution is needed before this meets production data — this is the main
   blocker.
2. **Hero is binary.** No campaign weight, no date window, no audience targeting.
   Real CMS promotions usually have all three.
3. **The threshold assumes comparable relevance across queries.** 0.50 is a fixed
   cutoff on raw cosine similarity. Different embedding models and query lengths
   produce different similarity distributions, so one fixed threshold may be too
   strict on some queries and too loose on others.
4. **Single simulated query.** These findings come from one pre-baked relevance
   distribution. A real evaluation needs 15–20 live queries against Qdrant.

## Conclusion

The weighted scoring layer works as intended. It meaningfully re-ranks relevant
results using business signals, the breakdown returned per product makes every
placement explainable, and the relevance gate structurally prevents a boost from
surfacing an irrelevant product.

Recommend proceeding to integration, with the GA normalisation fix as the first
piece of work and weight validation against real behavioural data as the second.
