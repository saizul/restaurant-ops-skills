---
name: staff-rota-check
description: Check a restaurant staff rota before it is published. A script reads shifts (staff, role, date, start, end, including shifts past midnight) and minimum staffing per role and time (by weekday or date), and reports cover gaps per 30-minute slot, double bookings, too little rest between shifts, long shifts and weekly hours above the limits the user sets from contracts and local labour rules. Includes a rota-building routine. Use when the user asks to check or build a staff schedule, find gaps for a busy night, or check rest and hours before publishing the rota.
license: MIT
compatibility: Python 3.10+ standard library only. Limits are settings; the user sets them from contracts and local labour law. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Staff rota check

A rota fails in two ways: too few people at 8 pm on Friday, or a cook who closes at 1 am
and opens at 8. This skill checks both before the rota goes out. It does not decide labour
law: the user sets the rest, shift and weekly limits from contracts and local rules.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Check next week's rota", "do we have enough servers on Friday night?"
- Building a rota from availability and expected covers
- Someone called in sick: who can take the shift without breaking rest rules?

## When not to use

- Payroll and overtime pay: the payroll system and the contracts
- Hiring decisions

## Workflow

1. **Shifts** export from the scheduling tool or sheet; **needs** per role and time from
   expected covers (bookings, last year's same week). Ask the manager for both.
2. **Check**, with limits from contracts and local rules:
   ```bash
   python3 scripts/rota_check.py shifts.csv --needs needs.csv --min-rest 11 --max-week 48
   ```
3. **Fix gaps** by moving or extending shifts of people who still have hours and rest; the
   output lists hours per person. See [references/rota-routine.md](references/rota-routine.md).
4. **Re-run** after every change and before publishing; share the rota at least a week ahead.

## Output

```text
$ python3 scripts/rota_check.py shifts.csv --needs needs.csv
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
