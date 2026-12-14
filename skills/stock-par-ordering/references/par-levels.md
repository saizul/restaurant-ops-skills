# Par levels

Par is the amount you want on the shelf right after a delivery.

    par = daily use x days until the next delivery + safety stock

- **Daily use**: average of the last 2-4 weeks from counts and deliveries, by weekday if
  weekends differ.
- **Days until next delivery**: from the supplier's schedule (daily for meat and dairy,
  weekly for dry goods).
- **Safety stock**: half a day to one day of use for items that must never run out; less for
  slow, expensive items.
- **Shelf life**: from the supplier and your own storage; the script never orders more than
  can be used within it.

## Stock count routine

1. Same time every day (after close or before the first delivery).
2. Same order every day: walk-in, freezer, dry store, bar.
3. Count in the sheet's units; open packs count as fractions.
4. Two people for high-value items (meat, seafood, alcohol).
5. Write waste separately: it explains why use is higher than sales.

Review par every month and after menu changes.
