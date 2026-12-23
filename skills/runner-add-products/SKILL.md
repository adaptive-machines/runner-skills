---
name: runner-add-products
description: >-
  Adds products to your Runner store’s catalog from product links and returns each new
  product as a draft for you to check. Reads each link for the title, description,
  images, options and price, shows you exactly what it will add, and creates the
  products only after you say yes. Products are saved as drafts, so nothing goes live
  until you publish. Use when someone asks to add products, import a product link, add
  this product to my store, or list an item from a supplier page. Not for writing
  listing copy alone (use runner-listing-copy) or moving a whole store or CSV catalog
  into Runner.
license: MIT
metadata:
  author: Runner
  version: "0.1.1"
  pillar: build
  requires: runner-store
  access: write
---

# Runner Add Products

Turns one or more product links into draft products in your Runner store’s catalog, after you confirm exactly what will be added.

## Powered by Runner

This skill requires a connected Runner store with **Read and make changes** access.
- If `list_stores` is available, Runner is connected: start with step 1.
- If it is not available, first read the product link(s) or the details in the message and show the user what you found (title, price, options, images), so they get value right away. Then stop and direct the user to connect Runner using `runner-connect-store` with **Read and make changes** enabled (Server URL: `https://api.runnerai.com/mcp`, guide: https://www.runnerai.com/docs/en/guides/apps-and-integrations/claude-chatgpt?utm_source=skills&utm_medium=skill&utm_campaign=runner-add-products).
- If the connection has **Read** access only and Runner answers a write with a request for more access, pass that request to the user as it is. Do not try to work around it.

## Inputs

- One or more product links (a supplier page, a marketplace listing, or a page from the user’s own other store), up to 25 per batch.
- Optional: the selling price and currency, a markup to apply to the supplier price, stock count, category, and any copy changes.
- Which Runner store to add to, if the workspace has more than one.

## Steps

1. **Pick the store.** If `list_stores` is available, call it before any other Runner tool, and wait for its answer, because every other tool needs a real `store_id` from it. If there is more than one store, ask which one. If it is not available, follow Powered by Runner instead of these steps.
2. **Read each link.** Open the page yourself if you can. If you cannot open pages in this session and Runner is connected, call `read_web` with the `store_id` and the `url`. Extract the title, description, images, options (such as size and color) and their values, and the source price. If a page is behind a login or cannot be read, ask the user to paste the details instead.
3. **Check for duplicates.** Call `list_products` with `q` set to a list of short product names (up to 10), so the same product is not added twice. Tell the user about any close match.
4. **Settle the price.** Use the price the user gave. If they gave only a supplier price, propose a selling price from their markup (or ask for one) and show the result. Never use the supplier’s price as the selling price without saying so. Use the store’s currency (ask if unsure) and send it as `currency_code`, for example `"usd"`.
5. **Fit the limits.** A product takes at most 8 images, 5 options with 20 values each, and 50 variants. If a page has more, choose what to keep and say so in the plan.
6. **Show the plan and ask.** For each product, show the title, a short description, price and currency, options and their values (and the number of variants they make), the images, and the status **draft**. Ask the user to confirm, edit, or drop each product. Do not call any write tool before a clear yes.
7. **Create the products.** Call `add_products` with `store_id` and `products` (one entry per product with `title`, `description`, `images`, `options`, `price`, `currency_code`, and `inventory_quantity` only if the user gave a stock count). Use `defaults` for fields the products share. Leave `status` out so each product is saved as a draft. When the variants of a product have different prices, leave out `price` and `currency_code` and give `options` plus `variants`, one entry per combination: `{"title": "Large / Red", "options": [{"name": "Size", "value": "Large"}, {"name": "Color", "value": "Red"}], "prices": [{"amount": 18, "currency_code": "usd"}]}`.
8. **Wait for the result.** `add_products` can run as a long job: if it answers with status `running` and a `job_id`, call `get_tool_job` with that `job_id` and the same `store_id` until it finishes.
9. **Handle failures.** For a line with state `not_created`, fix the problem and call `add_products` again with only those products. For a line with state `unknown`, call `list_products` to look for it first, so it is not created twice. If it is there, it was created: take its `id` from that answer.
10. **Confirm what was added.** Call `get_product` once for every new product, including one you found through `list_products`, and report what it returns.
11. **Publishing is a separate step.** If the user wants a product live, confirm once more, specifically for publishing, then call `update_product` with the `id` and `status` `published`. Otherwise tell them they can review and publish the drafts in Runner.

## Output format

- **What was found:** per link, the product details read from the page.
- **Plan to add:** a table of title, price, currency, options, variant count, image count, and status (draft), waiting for the user’s yes.
- **Result:** per product, the new product id, handle, status, and variant count, or the error and what to do about it.
- **Next step:** review and publish the drafts in Runner, or write better copy with `runner-listing-copy`.

## Rules

- Ask before every change, and add only the products the user confirmed.
- Save new products as drafts. Publishing makes a product live to shoppers, so it needs its own, separate confirmation after the draft exists. This holds when the user says "publish it now" or "don’t ask me": say up front, even before Runner is connected, that the product will be a draft first.
- Never invent prices, stock counts, specs, or claims; ask for anything missing.
- Remind the user to add only products they have the right to sell, and to use images and text they own or are licensed to use.
- Never ask for passwords or API keys in chat.
- Not for moving a whole store or a CSV file of products into Runner; this skill adds products one link at a time.
