# Runner Skills

Official [Runner AI](https://www.runnerai.com) agent skills for Claude, ChatGPT, Claude Code, Codex, Cursor, and other AI coding agents.

## Install

Install all skills with the `skills` CLI:

```bash
npx skills add adaptive-machines/runner-skills
```

Or install a single skill:

```bash
npx skills add adaptive-machines/runner-skills --skill runner-cro-audit
```

### Claude app (`.skill` downloads)

Download any `.skill` package from the [latest GitHub Release](https://github.com/adaptive-machines/runner-skills/releases/latest) and upload it in Claude (**Settings → Capabilities → Skills**).

### Connecting a Runner store (MCP)

Skills marked **Runner · Read** or **Runner · Write** work on your live Runner store through the Runner MCP server:

- **Server URL:** `https://api.runnerai.com/mcp`
- **Claude Code:** `claude mcp add --transport http runner https://api.runnerai.com/mcp`
- **Guide:** [Connect Runner to Claude or ChatGPT](https://www.runnerai.com/docs/en/guides/apps-and-integrations/claude-chatgpt)

## Skills

### Start here
| Skill | Access | What it does |
| --- | --- | --- |
| [`runner-connect-store`](skills/runner-connect-store) | Public | Connects Runner to your AI app over MCP and checks that the connection works. |

### Research
| Skill | Access | What it does |
| --- | --- | --- |
| [`runner-product-selection`](skills/runner-product-selection) | Runner · Read | Picks 3-5 products to sell from CJ Dropshipping, each with its margin and shipping cost. |

### Build
| Skill | Access | What it does |
| --- | --- | --- |
| [`runner-clone-website`](skills/runner-clone-website) | Runner · Write | Clones a page from another website into your Runner storefront and returns a preview link. |

### Grow
| Skill | Access | What it does |
| --- | --- | --- |
| [`runner-cro-audit`](skills/runner-cro-audit) | Public | Audits a product page for conversion and returns the top five fixes, ranked, with rewritten copy. |
| [`runner-ad-brief`](skills/runner-ad-brief) | Public | Writes an ad creative brief for one product with angles, hooks, a video script and ad copy. |
| [`runner-cart-emails`](skills/runner-cart-emails) | Public | Writes an abandoned cart email sequence with timing, subject lines and body copy. |
| [`runner-store-seo`](skills/runner-store-seo) | Runner · Read | Audits your Runner store’s SEO and returns P0 and P1 fixes in priority order. |

### Operate
| Skill | Access | What it does |
| --- | --- | --- |
| [`runner-store-review`](skills/runner-store-review) | Public | Runs a weekly store review from the numbers you paste in and returns what to do this week. |
| [`runner-profit-check`](skills/runner-profit-check) | Public | Breaks down the cost of one order and shows the profit left after every cost. |

## License

[MIT](LICENSE)
