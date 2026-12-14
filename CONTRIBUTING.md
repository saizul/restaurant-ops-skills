# Contributing to restaurant-ops-skills

Thanks for helping. Issues and pull requests are welcome, from typo fixes to new skills.

## Good first contributions

1. recipe_cost.py: read ingredient prices from supplier invoices CSV
2. menu_matrix.py: compare two periods and show class changes
3. par_order.py: weekday-specific par levels
4. rota_check.py: export one calendar file per person
5. temp_log_check.py: cooling checks (two-stage cooling) and probe calibration log
6. New skill: daily-cash-up (sales, card, cash, delivery apps and differences)

## Development setup

```bash
git clone https://github.com/saizul/restaurant-ops-skills.git
cd restaurant-ops-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are read-only, offline and standard-library only.
- No invented numbers: no market prices, "typical food cost" or labour rules. The restaurant's own data and settings only.
- No real staff, guest or supplier names in fixtures.
- Food safety and labour limits stay configurable and are described as guidance.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.
