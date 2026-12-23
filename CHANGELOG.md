# Changelog

## Unreleased

- Improve the 9 skills added in v0.2.0 after testing them with real merchant prompts. See [`evals/`](evals/README.md) for the prompts, checks and results.
- `runner-weekly-report` now compares orders and revenue with the week before on every plan.
- `runner-add-products` always saves a draft first, and states the limits on images, options and variants.
- `runner-clone-website` returns the preview link and no longer the address of the live store.

## v0.2.0 (2026-12-22)

Completes the 18-skill Pilot with 9 more skills:

- `runner-niche-validation` (Research · Public)
- `runner-competitor-teardown` (Research · Public)
- `runner-listing-copy` (Build · Public)
- `runner-add-products` (Build · Runner Write)
- `runner-ugc-scripts` (Grow · Public)
- `runner-review-mining` (Grow · Public)
- `runner-geo-audit` (Grow · Public)
- `runner-review-replies` (Operate · Public)
- `runner-weekly-report` (Operate · Runner Read)

## v0.1.0 (2026-12-21)

Initial Pilot release with 9 official Runner AI skills:

- `runner-connect-store` (Start here · Public)
- `runner-product-selection` (Research · Runner Read)
- `runner-clone-website` (Build · Runner Write)
- `runner-cro-audit` (Grow · Public)
- `runner-ad-brief` (Grow · Public)
- `runner-cart-emails` (Grow · Public)
- `runner-store-seo` (Grow · Runner Read)
- `runner-store-review` (Operate · Public)
- `runner-profit-check` (Operate · Public)
