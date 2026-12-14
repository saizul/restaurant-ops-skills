# restaurant-ops-skills

[![CI](https://github.com/saizul/restaurant-ops-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/restaurant-ops-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/restaurant-ops-skills?sort=semver)](https://github.com/saizul/restaurant-ops-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Agent Skills that help Claude Code and Codex run the daily operations of a restaurant, cafe or cloud kitchen: what each plate really costs, which dishes earn their place, what to order tonight, a rota that covers Friday night, temperature logs that pass inspection and calm replies to reviews, in Bangla and English.**

Built for independent restaurants, cafes and cloud kitchens, with Bangladesh in mind
(biryani, kala bhuna, paratha, VAT on menu prices) but useful anywhere. Every number comes
from your own sheets; the skills never invent prices, benchmarks or rules, and nothing is
ordered, published or posted without you.

- **Deterministic helpers.** Five standard-library-only Python scripts with text or JSON output and CI-friendly exit codes.
- **Bilingual.** Review replies and templates in Bangla and English.
- **Private.** Scripts are offline and read only the files you name.
- **Tested.** 30+ unit tests on Python 3.10-3.13 in CI, plus a validator for the skill format and the plugin manifests.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [recipe-costing](skills/recipe-costing/SKILL.md) | Plate cost from recipes and your ingredient prices with units, yield and batch portions; food cost % against menu price (VAT aware); price at a target %; flags missing prices | "Which dishes are over 32% food cost now?" |
| [menu-engineering](skills/menu-engineering/SKILL.md) | Stars, plowhorses, puzzles and dogs per category from sales and plate costs, with menu mix, margins and actions; flags dishes sold below cost | "Which dishes should we drop from the new menu?" |
| [stock-par-ordering](skills/stock-par-ordering/SKILL.md) | Order to par rounded to packs, perishables capped by shelf life and daily use, urgent items, per-supplier totals and an order CSV | "Here is tonight's count: what do we order?" |
| [staff-rota-check](skills/staff-rota-check/SKILL.md) | Cover gaps per role and 30-minute slot, double bookings, rest between shifts, long shifts and weekly hours against your limits | "Do we have enough servers on Friday night?" |
| [food-safety-temperature-logs](skills/food-safety-temperature-logs/SKILL.md) | Out-of-range readings for fridges, freezers, hot holding, cooking and deliveries, missing corrective actions, missed checks, repeat units; configurable limits | "Check this week's fridge logs before the inspection" |
| [guest-review-replies](skills/guest-review-replies/SKILL.md) | Reply templates in Bangla and English for good, mixed, bad, illness and fake reviews; rules for public replies | "Reply to this 2-star Google review" |

## Examples

Real output from the invented data in `tests/fixtures/`.

**Recipe costing (invented prices)**:

```text
$ python3 skills/recipe-costing/scripts/recipe_cost.py ingredients.csv recipes.csv --menu menu.csv --target 32
Target food cost 32%
| Dish | Plate cost | Menu price | Food cost % | Price at target (before VAT) | Status | Biggest costs |
|---|---:|---:|---:|---:|---|---|
| Paratha | 19.42 | 30 | 64.7% | 70 | over target | Ghee 14, Flour 5.42 |
| Beef burger | 198.45 | 380 | 52.2% | 630 | over target | Beef 137.65, Cheese slice 30, Burger bun 25 |
| Beef kala bhuna | 208.13 | 420 | 49.6% | 660 | over target | Beef 183.53, Spice mix 9, Onion 8 |
| Chicken biryani | 143.32 | 320 | 44.8% | 450 | over target | Chicken (whole) 85.71, Ghee 26.25, Basmati rice 17.5 |
| Egg curry | 43.28 | 150 | 28.9% | 140 | missing data | Egg 26, Spice mix 7.2, Onion 5.33 |
| Dal | 11.53 | 80 | 14.4% | 40 | ok | Lentils 6.5, Cooking oil 1.9, Spice mix 1.8 |
  ! Egg curry: no price or unit mismatch for Tomato
```

**Menu engineering**:

```text
$ python3 skills/menu-engineering/scripts/menu_matrix.py sales.csv costs.csv --by-category
## mains (average margin 180.52, popular from 17.5% of mix)
| Dish | Sold | Mix | Price | Cost | Margin | Total margin | Class | Action |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Beef kala bhuna | 260 | 31.7% | 420 | 208.13 | 211.87 | 55086.2 | star | keep quality and portion; feature it |
| Chicken biryani | 410 | 50% | 320 | 143.32 | 176.68 | 72438.8 | plowhorse | raise price slightly or cut plate cost; pair with high-margin sides |
| Beef burger | 60 | 7.3% | 380 | 198.45 | 181.55 | 10893 | puzzle | move to a better menu spot, rename or recommend it; check the price |
| Egg curry | 90 | 11% | 150 | 43.28 | 106.72 | 9604.8 | dog | rework or remove, unless it serves a purpose (kids, dietary) |

## sides (average margin 27.77, popular from 35% of mix)
| Dish | Sold | Mix | Price | Cost | Margin | Total margin | Class | Action |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Paratha | 900 | 70.3% | 30 | 19.42 | 10.58 | 9522 | plowhorse | raise price slightly or cut plate cost; pair with high-margin sides |
| Dal | 380 | 29.7% | 80 | 11.53 | 68.47 | 26018.6 | puzzle | move to a better menu spot, rename or recommend it; check the price |
  ! Vegetable bhaji: no plate cost
```

**Supplier order from the stock count (shortened)**:

```text
$ python3 skills/stock-par-ordering/scripts/par_order.py stock.csv --by-supplier
## City Meat House
| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |
|---|---:|---:|---|---:|---:|---|---|
| Beef | 14 | 25 | 1 x 5 kg | 2.8 | 3900 | order | capped from 3 to 1 pack(s): shelf life 4 days at 5/day |
Order total: 3900

## Fresh Poultry Co
| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |
|---|---:|---:|---|---:|---:|---|---|
| Chicken (whole) | 6 | 30 | 2 x 10 kg | 0.7 | 6400 | urgent | capped from 3 to 2 pack(s): shelf life 3 days at 9/day; only 0.7 day(s) of stock |
| Egg | 40 | 180 | 5 x 30 pcs | 1.6 | 1950 | order |  |
Order total: 8350

...
```

**Rota check**:

```text
$ python3 skills/staff-rota-check/scripts/rota_check.py shifts.csv --needs needs.csv
| Staff | Shifts | Hours |
|---|---:|---:|
| Babul | 2 | 16 |
| Habib | 2 | 16.5 |
| Jamal | 2 | 18 |
| Rumana | 2 | 16 |
| Shila | 2 | 11.5 |
| Tareq | 2 | 10 |

Cover gaps:
  - Fri 18 Dec server: 19:00-22:00 has as few as 2 of 4
Problems:
  - Habib: only 7.5 h rest between Sat 00:30 and Sat 08:00 (min 11)
```

**Temperature log review**:

```text
$ python3 skills/food-safety-temperature-logs/scripts/temp_log_check.py temp_log.csv --per-day 2
6 units checked

Out of range (5):
  - 2026-12-12 19:30 Bain-marie: 58 C (limit >= 63) -> reheated curry to 80 C and reset dial
  - 2026-12-13 09:00 Walk-in fridge: 6.5 C (limit <= 5) -> door left open; moved high-risk food to reach-in; rechecked 4.5 at 10:00
  - 2026-12-13 17:00 Walk-in fridge: 5.5 C (limit <= 5) -> NO ACTION WRITTEN
  - 2026-12-14 11:00 Chicken delivery: 9.5 C (limit <= 8) -> rejected batch; supplier informed
  - 2026-12-14 13:00 Beef burger patty: 71 C (limit >= 75) -> NO ACTION WRITTEN

Missed checks (1):
  - Freezer 1: 1 of 2 checks on Sun 13 Dec

Limits are common guidance; follow your local rules and food safety plan.
```

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/restaurant-ops-skills
/plugin install restaurant-ops-skills@restaurant-ops-skills
```

Plugin skills are namespaced, e.g. `/restaurant-ops-skills:recipe-costing`. Claude
also picks them up when your request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/restaurant-ops-skills.git
mkdir -p ~/.claude/skills && cp -r restaurant-ops-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/restaurant-ops-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/restaurant-ops-skills.git
mkdir -p ~/.agents/skills && cp -r restaurant-ops-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a
folder with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own
with `--help`.

## Example prompts

- "Here are our ingredient prices and recipes. What does each dish cost, and which are over 32%?"
- "Use last month's sales and the plate costs: which dishes do we keep, push or drop?"
- "Tonight's count is attached. Make tomorrow's order per supplier."
- "Check next week's rota; we need 4 servers on Friday from 7 to 10 pm, 11 hours rest minimum."
- "Review this week's temperature log before the inspection on Monday."
- "Reply to this 2-star Google review in Bangla; the biryani was cold and the wait was 40 minutes."

## FAQ

**Does it order from suppliers or post replies?**
No. It prepares orders, checks and drafts. The manager sends orders and posts replies.

**Where do prices and targets come from?**
From you. The repo has no ingredient prices, supplier rates or food cost benchmarks; fixture prices are invented.

**Are the temperature limits and labour limits legal advice?**
No. They are defaults you can change; your local rules, contracts and food safety plan decide.

**Is my data sent anywhere?**
The scripts are offline. Your agent reads their output, so avoid pasting staff or guest data into chats you do not control.

## Development

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports: [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © Saizul Amin
