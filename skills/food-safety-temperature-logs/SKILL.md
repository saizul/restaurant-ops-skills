---
name: food-safety-temperature-logs
description: Review kitchen temperature logs for fridges, freezers, hot holding, cooking and reheating core temperatures and chilled or frozen deliveries. A script flags readings out of range against default limits that the user can override for local rules, readings with no corrective action written, days with missed checks per unit and units out of range on several days, so problems are fixed before an inspection. Includes corrective action guidance. Use when the user asks to check temperature records, prepare for a food safety inspection, set up a log sheet, or decide what to do about a reading out of range.
license: MIT
compatibility: Python 3.10+ standard library only. Default limits are common guidance; local rules and the food safety plan decide. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Food safety temperature logs

Logs only protect guests if someone reads them. This skill reads a week of temperature
records and shows what an inspector would ask about: readings out of range, missing
corrective actions, missed checks and units that keep failing. It is not a substitute for
the restaurant's food safety plan or local rules, and says so.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Check this week's fridge and hot-holding logs"
- Preparing for a food safety inspection
- A reading was out of range and staff ask what to do
- Setting up a log sheet for a new kitchen

## When not to use

- Diagnosing a broken fridge: call a refrigeration technician
- Medical questions about a guest who fell ill: tell the manager, follow local reporting rules

## Workflow

1. **Collect the log** as CSV (date, time, unit, type, temp_c, initials, action). Ask which
   limits the restaurant's plan or local authority uses; pass them with `--limit`.
2. **Check**:
   ```bash
   python3 scripts/temp_log_check.py temp_log.csv --per-day 2
   ```
3. **For every reading out of range without an action**, write what was done (or must be
   done now) using [references/corrective-actions.md](references/corrective-actions.md).
4. **Repeat problems**: a unit out of range on two or more days needs a technician and a
   daily recheck until fixed.
5. **Missed checks**: agree who checks when, and put the sheet next to the unit.

## Output

```text
$ python3 scripts/temp_log_check.py temp_log.csv --per-day 2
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
