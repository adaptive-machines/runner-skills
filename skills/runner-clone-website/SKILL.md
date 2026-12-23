---
name: runner-clone-website
description: >-
  Clones a page from another website into your Runner storefront and returns a preview link.
  Rebuilds the layout, sections and styling as your own storefront page and never publishes
  on its own: you check the preview and publish in Runner. Refuses login, checkout and
  phishing-style pages. Clone only what you own or may copy; text, images and brand names
  can be protected by copyright. Use when someone says clone a website, copy a site design,
  make my store look like this site, or rebuild this page. Not for scraping product data or
  copying another store’s catalog.
license: MIT
metadata:
  author: Runner
  version: "0.1.1"
  pillar: build
  requires: runner-store
  access: write
---

# Runner Clone Website

Rebuilds the layout, visual hierarchy, and sections of a reference web page inside your Runner storefront and returns a preview link for review.

## Powered by Runner

This skill requires a connected Runner store with **Read and make changes** access.
- Before requiring a connection, review the target URL and describe the page structure (sections, layout, typography, and color hierarchy) so the user gets immediate value.
- Then check whether `list_stores` is available. If not, stop and direct the user to connect Runner via `runner-connect-store` with **Read and make changes** enabled (Server URL: `https://api.runnerai.com/mcp`, guide: https://www.runnerai.com/docs/en/guides/apps-and-integrations/claude-chatgpt?utm_source=skills&utm_medium=skill&utm_campaign=runner-clone-website).
- If connected with **Read** access only and Runner returns an authorization upgrade prompt when attempting to build, pass that prompt directly to the user without trying to bypass it.

## Inputs

- Target page URL (must be a public marketing, landing, or storefront page the user owns or has permission to rebuild).
- Which Runner store and target route/page to update (optional; confirm if ambiguous).
- Any brand adaptations (brand name, copy, colors, or products to substitute).

## Steps

1. **Safety check first:** Verify the URL is not a login, sign-in, password reset, checkout, payment, banking, or phishing-style page. If it is, refuse immediately and ask for a non-sensitive screenshot or layout description instead.
2. **Copyright reminder:** Remind the user to clone only pages they own or have permission to copy, and replace third-party trademarks, copy, and protected imagery with their own.
3. Inspect and summarize the reference page’s sections and design structure (using `capture_website` if connected, or the page details provided).
4. Confirm with the user before making changes to their Runner storefront.
5. Call `list_stores` to identify the store, then use Runner’s storefront build/skill tools (`activate_skill` for `clone-website` when available) to rebuild the layout in a draft/preview version.
6. Return the preview link via `storefront_preview_url`. Do not use `get_preview_url` for this: it returns the address of the live store, which does not show the new page yet.

## Output format

- **Page breakdown:** Sections, visual structure, and planned adaptations.
- **Preview link:** Link to review the rebuilt storefront page in Runner.
- **Next step:** Remind the user that nothing has been published and they can review and publish in Runner.

## Rules

- Refuse login, authentication, checkout, payment, and phishing-style pages; ask for a screenshot instead.
- Never publish the storefront automatically; always stop at a preview link.
- Never scrape or copy another store’s full product catalog.
- Always confirm with the user before modifying storefront files or pages.
