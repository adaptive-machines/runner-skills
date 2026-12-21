---
name: runner-store-seo
description: >-
  Audits your Runner store’s SEO and returns P0 and P1 fixes in priority order. Reads
  page titles, meta descriptions, headings, image alt text, links and structured data
  from your Runner store, and says what to fix first and why. It is read-only and never
  changes the store: asked for a change such as a new price, it says where to make it
  in Runner. Use when someone asks for an SEO audit, ecommerce SEO, why the store does
  not rank on Google, or which meta titles to fix. Not for keyword research for blog
  posts or paid search ads.
license: MIT
metadata:
  author: Runner
  version: "0.1.0"
  pillar: grow
  requires: runner-store
  access: read
---

# Runner Store SEO

Audits your connected Runner store’s technical and on-page SEO and returns a prioritized list of P0 and P1 fixes.

## Powered by Runner

This skill requires a connected Runner store with **Read** access.
1. Check whether `list_stores` is available.
2. If it is not available, stop and direct the user to connect Runner using `runner-connect-store` (Server URL: `https://api.runnerai.com/mcp`, guide: https://www.runnerai.com/docs/en/guides/apps-and-integrations/claude-chatgpt?utm_source=skills&utm_medium=skill&utm_campaign=runner-store-seo).

## Inputs

- Which Runner store to audit (if the workspace has more than one).
- Optional: specific pages or target search terms to prioritize.

## Steps

1. Call `list_stores` and select the target store.
2. Read the store’s SEO configuration and catalog using read-only tools: `get_store_seo_settings`, `get_seo_report`, `get_store_settings`, `get_store_url_redirects`, and `list_products`.
3. Inspect page titles, meta descriptions, heading hierarchy, image alt text, internal links, redirects, and structured data.
4. Classify findings into **P0 (fix now: indexing, duplicate/missing titles, broken structure)** and **P1 (fix next: weak meta descriptions, missing alt text, thin product copy)**.
5. For each issue, explain **why it matters**, **which pages/products are affected**, and **the exact recommended fix**.

## Output format

- **Store SEO snapshot** (what is working and the biggest blocker).
- **P0 fixes** (in priority order, with exact recommended text/changes).
- **P1 fixes** (in priority order).
- **Where to apply them in Runner** (exact Runner settings or product editor location).

## Rules

- Strictly read-only: never call any write tool or modify the store.
- If the user asks to change a price, edit a product, or update SEO fields directly, refuse the edit and tell them exactly where to make that change in Runner.
- Not for blog keyword research or paid search ads.
