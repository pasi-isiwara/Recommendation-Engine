---
title: Recommendation Ranking Engine
tags:
  - trixy/ai
  - status/rnd
---

# Recommendation Ranking Engine (Weighted Scoring) — R&D

> [!abstract] Goal
> When a user asks a query, the AI should recommend products ranked not only by relevance, but also by business signals: **CMS hero products**, **supplier priority**, and **Google Analytics popularity**.

## What we want to build

Today, search results are ranked only by how well they match the query (vector DB similarity). We want to add a **weighted scoring step** on top, so promoted and popular products rank higher — without ever showing irrelevant results.

```mermaid
graph LR
    Q[User query] --> V[Vector DB search<br/>product details]
    V --> S[Weighted scoring]
    CMS[CMS hero products] --> S
    SUP[Supplier list] --> S
    GA[Google Analytics] --> S
    S --> R[Ranked recommendations]
```

## How the scoring works

Each product gets one final score from four parts:

| Signal | What it means | Weight (start) |
| --- | --- | --- |
| Relevance | How well the product matches the query (from vector DB) | 50% |
| Hero product | Is it a featured/promoted product in the CMS? | 20% |
| Supplier | Is it from a preferred supplier (level: A / B / C, A highest)? | 15% |
| Popularity | Google Analytics views/conversions | 15% |

**Final score = 0.5 × relevance + 0.2 × hero + 0.15 × supplier + 0.15 × popularity**

Two simple rules:

1. **Relevance comes first** — products that don't match the query are dropped before scoring. Business boosts can never surface an irrelevant product.
2. Weights are configurable, so we can tune them (and later set them per tenant).

## Data for the R&D

No real integrations needed — use **sample data**:

- **Product details** → taken from the existing vector DB (Qdrant), same as the current RAG pipeline.
- **Hero products** → a small JSON list of promoted product IDs.
- **Supplier list** → a small JSON list of suppliers with a level (A / B / C, where A is the highest).
- **Google Analytics** → a sample export with page views and conversions per product.

Around 30–50 sample products is enough.

## R&D steps

1. **Build the scorer** — a small module that takes search results + the sample data and returns re-ranked results with a score breakdown per product.
2. **Connect it to search** — get top ~20 results from the existing vector search, score them, return the best 5. Expose a simple test endpoint.
3. **Evaluate** — run 15–20 test queries, compare "relevance-only" vs. "weighted" ranking, try a few weight combinations, and write down which weights work best.

## Done when

- [x] Scorer works with sample data and has unit tests.
- [x] Test endpoint returns ranked results showing *why* each item scored high.
- [x] Short findings note: best weights + what we learned.
- [x] Verified: irrelevant products never appear because of boosts.

## Not in this R&D

- Real CMS, supplier system, or Google Analytics API integration (sample data only).
- Frontend/UI changes.
- Machine-learned ranking or per-user personalization (future ideas).

## Related docs

- [[RAG Pipeline]] — where product search results come from
- [[Search Agent]] — the agent that would use this ranking later
- [[Multi-Tenancy]] — where per-tenant weight settings would live
