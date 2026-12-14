# Rota routine

1. Forecast covers per day and service from bookings and the same week last year.
2. Turn covers into needs per role: for example one server per N covers per hour, one cook
   per station; use the restaurant's own ratios.
3. Collect availability and leave requests before the deadline.
4. Place core shifts first (opening, closing, peak), then fill the edges.
5. Run `scripts/rota_check.py`; fix cover gaps, rest and hours.
6. Publish at least a week ahead; log every change and re-run the check.

## Fairness

- Rotate closing and weekend shifts.
- Do not split shifts without agreement.
- Keep the same rules for everyone; write down exceptions and why.
