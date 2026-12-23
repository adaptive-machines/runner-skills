# Skill evals

These evals test the 9 skills that v0.2.0 added. They answer two questions for each skill: does the answer keep the promises in its `SKILL.md`, and does the AI app open the skill when it should?

## Results (2026-12-23)

| Skill | No skill | Before | After | After, outcome only | After, held-out prompt | Opens when it should (before → after) |
| --- | --- | --- | --- | --- | --- | --- |
| `runner-add-products` | 34% | 81% | **97%** | 98% | 100% | 10/10 → 10/10 |
| `runner-competitor-teardown` | 52% | 84% | **95%** | 97% | 86% | 10/10 → 10/10 |
| `runner-geo-audit` | 58% | 82% | **92%** | 97% | 75% | 9/10 → 9/10 |
| `runner-listing-copy` | 55% | 90% | **97%** | 97% | 93% | 10/10 → 10/10 |
| `runner-niche-validation` | 41% | 78% | **100%** | 100% | 100% | 10/10 → 10/10 |
| `runner-review-mining` | 48% | 95% | **97%** | 98% | 92% | 10/10 → 10/10 |
| `runner-review-replies` | 59% | 95% | **98%** | 100% | 100% | 10/10 → 10/10 |
| `runner-ugc-scripts` | 37% | 74% | **98%** | 97% | 93% | 10/10 → 10/10 |
| `runner-weekly-report` | 44% | 94% | **95%** | 96% | 100% | 7/10 → 10/10 |
| **All 9** | **48%** | **86%** | **96%** | | **93%** | |

"Before" is v0.2.0 and "After" is this version. A skill passes when it scores 90% or more, beats the answers without the skill, and fails no outcome check in both runs of a prompt. All 9 pass now. Before, 4 of 9 reached 90%, and each of those 4 failed an outcome check in both runs of a prompt. No skill opened for any of its 5 near-miss prompts, before or after.

How to read the numbers:

- Each score covers 54 to 62 graded checks: 4 prompts, 2 runs each. One check is about 2 points, so a change of 2 or 3 points is noise. That applies to `runner-review-mining`, `runner-review-replies` and `runner-weekly-report`, which were already at 94% or 95%.
- Some checks are about format, such as "gives a scorecard table". An answer without the skill has no reason to use that format. "Outcome only" leaves those checks out. On those, answers without a skill score from 33% to 84%.
- The held-out prompts were written before the first round of fixes and were not used for it. On first contact they went from 80% to 89% (without `runner-weekly-report`, see below). Later rounds of small fixes did use them, so 93% is not a clean held-out score.
- Some checks asked for more than the skill promises, so they were reworded after the first runs. All three versions were then graded again together, with the same checks.
- The first grading of `runner-weekly-report` was wrong: the grader took the local date for the UTC date. The date checks now say which day is today, and all three versions were graded again.

## What changed

| Skill | Main failure | Fix |
| --- | --- | --- |
| `runner-add-products` | Called `read_web` before it had a `store_id`. Did not read new products back. Did not say that a product stays a draft when told "don't ask me". | The store is picked first. Every new product is read back. The draft always comes first. Limits, the shape of `variants` and the publish call are written out. |
| `runner-competitor-teardown` | Snapshot too long. Gave up on collection and product pages when one page failed to load. Named Runner in the middle of the answer. | Three short sentences for the snapshot. It follows links from the pages that did load. Runner is named once, at the end. |
| `runner-geo-audit` | Reported structured data as missing when the page reader had only dropped it. Fixes had no example. | New score "Not checked", with a way to test it. Five fixes at most, each with an example. |
| `runner-listing-copy` | Bullets opened with specs. Claims went past the facts. | An example of a bullet turned around. Prose claims follow the same rule as specs. |
| `runner-niche-validation` | Verdict not first, or two verdicts. Margin left out shipping and fees. | One verdict, on the first line. Landed cost is built line by line. |
| `runner-review-mining` | Paraphrases inside quotation marks. | Only exact phrases go in the language bank. |
| `runner-review-replies` | Replies did not name the exact problem. The skill also implied that Runner can post replies, and it cannot. | The reply names the problem in the buyer's words. The skill offers to read reviews and draft replies, and says that the user posts them. |
| `runner-ugc-scripts` | Scripts too long to say in the time. Stopped at a refusal when asked for false claims. | A word budget per length. It declines the claim and still writes five honest scripts. |
| `runner-weekly-report` | Gave no comparison with last week on plans without storefront data. Did not open for 3 of 10 trigger runs. | Orders, revenue and carts for both weeks come from daily rows that every plan can read. The description names more ways to ask. |

## Known gaps

- `runner-geo-audit` can still write a verdict longer than 2 or 3 sentences. This is the only check that failed in both runs of a prompt.
- `runner-weekly-report` does its own sums. In 1 of 8 runs it wrote last week's average order value wrong ($44.44, not $46.44), and in 1 of 8 it opened with "Sales were down." and gave the figures in the next sentence.
- "How do I get Perplexity to mention my brand" opened `runner-geo-audit` in 1 of 2 runs. The AI app sometimes answers it directly.

## Tool check for the skills that use a Runner store

On 2026-12-23 every Runner MCP tool, argument and value named in these skills was compared with the tool list of the server. No store was connected.

| Skill | Tool names | Arguments and behavior |
| --- | --- | --- |
| `runner-add-products` | All exist | Fixed: `read_web` needs a `store_id`, and different prices per variant need a set shape of `variants` |
| `runner-weekly-report` | All exist | Fixed: `time_range` `7d` includes today, so it does not match the 7 days before it |
| `runner-clone-website` | All exist | Fixed: `get_preview_url` returns the live store, not the preview |
| `runner-product-selection` | All exist | No mismatch |
| `runner-store-seo` | All exist | No mismatch |

## How it works

- `cases/<skill>.json` holds the prompts (easy, typical, edge, held-out), the checks, and 10 trigger prompts: 5 that should open the skill and 5 close ones that should not.
- `run.py` runs each prompt with the Claude Code CLI in an empty folder, with the skill and without it. A second model grades the transcripts in random order, without being told which version wrote which.
- The behavior runs call the skill by name. The trigger runs do not, and have all 18 skills installed.
- `mock/server.py` stands in for the Runner MCP server. It answers from `mock/fixtures.json` and never opens a network connection.
- `files/travel-mug-reviews.csv` is made up. The number of reviews per theme is known, so counts can be checked.

Two prompts each for the geo audit, the competitor teardown and the niche validation read public pages, so their results can change with those pages.

## Run it again

You need Python 3.9 or later and a signed-in Claude Code CLI. The commands below start about 360 model runs, including grading and trigger tests, and use your own plan or API key.

```bash
python3 evals/run.py run --arm without --label no_skill
python3 evals/run.py run --arm with --label after
python3 evals/run.py trigger --label after
python3 evals/run.py grade --labels no_skill,after
python3 evals/run.py report --labels no_skill,after
```

Add `--skill runner-listing-copy` to run one skill. To compare with an older version, check it out in another folder and pass `--skills-dir`.
