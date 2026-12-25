# Report notes

**Checks**
- 9 of 9 measures match `expected.json` in all 9 filter contexts: 81 of 81 comparisons, run as real DAX queries. Details: `check_results.csv`.
- Negative control: with the relationship from Year to Payment Reports switched off 37 of 81 comparisons fail; with late invoices instead of days in Median Days 25 fail. Both undone, 0 fail.

**DAX changed**
- Slowdown Risk: `+ 0` after the count of slowdowns. The draft returned blank instead of 0 for 2018, where companies have a next report but none of them slowed down.

**Differences from MODEL.md and PAGES.md**
- All measures sit in the table Key Measures. Axis limits, a sector note and the label column Sector Short were added; they are not in `expected.json`.
- The Sector filter and the sector charts leave out Unknown, Households and International bodies. The last two have three reports or fewer in 2025.
- On Sectors the filter changes the blue panel; the charts and the table always compare all sectors. A line chart of manufacturing and construction shows the figures of the message.
- On Warning signs the line chart shows three of the five groups, so that the lines stay readable.

**Open it**
- `SupplierPayments.pbip` is the project. Set the `DataFolder` parameter to your own `powerbi/data/` path (with a final backslash) and refresh.

**Not tested**
- Filters were tested by presetting three sectors and reloading, not by mouse clicks.
- Screen reader reading order, Power BI Service, mobile layout, and versions of Power BI Desktop other than 2.161.
