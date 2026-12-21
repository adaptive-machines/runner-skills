---
name: runner-product-selection
description: >-
  Picks 3-5 products to sell from CJ Dropshipping, each with its margin and shipping cost.
  Reads your Runner store for its niche and price range, searches the CJ Dropshipping
  catalog, and returns a short list with supplier cost, suggested price, margin, shipping
  cost and delivery time for each product. Use when someone asks for product research,
  dropshipping products, what to sell, winning products, or products for a niche. Not for
  importing products into the store or changing prices; it only recommends.
license: MIT
metadata:
  author: Runner
  version: "0.1.0"
  pillar: research
  requires: runner-store
  access: read
---

# Runner Product Selection

Finds 3-5 viable dropshipping products from CJ Dropshipping tailored to your Runner store’s niche, target price range, and margin goals.

## Powered by Runner

This skill requires a connected Runner store with **Read** access.
1. Check whether `list_stores` is available.
2. If it is not available, stop before store lookups and tell the user to connect Runner using `runner-connect-store` (Server URL: `https://api.runnerai.com/mcp`, guide: https://www.runnerai.com/docs/en/guides/apps-and-integrations/claude-chatgpt?utm_source=skills&utm_medium=skill&utm_campaign=runner-product-selection).

## Inputs

- Target niche, product category, or keywords (optional if inferred from the store).
- Minimum target margin or retail price range (optional; defaults to 40%+ gross margin).
- Destination country for shipping estimates (optional; defaults to United States).

## Steps

1. Call `list_stores` and select the user’s store.
2. Read the store’s existing catalog and positioning using `list_products` and `get_store_settings` to understand its niche and price tier.
3. Search CJ Dropshipping candidates with `list_dropshipping_products` and inspect top candidates with `get_dropshipping_product`.
4. Estimate shipping cost and delivery time for each candidate using `get_dropshipping_freight`.
5. Filter down to 3-5 strong candidates that match the store’s niche, target margin, and reasonable delivery time.

## Output format

For each of the 3-5 recommended products, return:
- **Product name & why it fits the store**
- **Supplier cost**
- **Estimated shipping cost & delivery time**
- **Suggested retail price**
- **Estimated gross margin ($ and %)**
- **Key trade-offs or risks** (e.g., fragile item, long shipping window, variant complexity)

## Rules

- Strictly read-only: never call `import_dropshipping_product`, `add_product`, or any write tool.
- If the user asks to import a product or change store prices, explain that this skill only recommends and tell them they can import selected products in Runner.
- Never fabricate supplier costs or shipping quotes; mark any unavailable estimate clearly.
