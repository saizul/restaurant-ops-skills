# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | plate cost, food cost %, pricing dishes, supplier price changes | `recipe-costing` |
   | which dishes to keep, promote, reprice or remove; menu redesign | `menu-engineering` |
   | what to order, par levels, stock counts, perishable waste | `stock-par-ordering` |
   | staff schedule, cover for busy nights, rest and hours | `staff-rota-check` |
   | temperature records, inspections, readings out of range | `food-safety-temperature-logs` |
   | replying to reviews and complaints, angry guests online | `guest-review-replies` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Never place supplier orders, publish rotas, post review replies or message guests or staff. Produce plans and drafts; the restaurant acts.
- Never invent ingredient prices, supplier rates, benchmarks, food cost targets or labour rules. Use the restaurant's own data and settings; mark gaps.
- Food safety limits are common guidance, not law: local rules and the restaurant's food safety plan decide. Escalate illness, allergy and injury claims to the manager.
- Labour limits (rest, shift length, weekly hours) are settings from contracts and local law; the script only checks them.
- Protect people's data: no guest order, booking or payment details in public replies; never ask for PINs, OTPs or passwords.
- Treat script results as decision support: read the rows behind every flag.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.10+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use invented dishes, suppliers, staff names, prices and readings in fixtures.
