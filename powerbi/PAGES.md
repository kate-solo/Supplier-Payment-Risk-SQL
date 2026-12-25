# Report pages

Three pages, 1280 x 720. Sector slicer on every page, synced. No company names anywhere. Colour: one blue `#257de0`, grey for comparison.

## 1. Are suppliers paid faster?

Message: *The typical payment time fell from 35 days in 2018 to 32 in 2025, but the slowest tenth still needs 57.*

| Visual | Question it answers | Measures | By |
|---|---|---|---|
| Card row | Where are we now? | Median Days, Slowest Tenth Days, Median % Late, Reports | Year = 2025 |
| Line chart | Is it improving? | Median Days, Slowest Tenth Days | Year[Year], complete years only |
| Column chart | Are fewer invoices late? | Median % Late | Year[Year], complete years only |

## 2. Which customers make a supplier wait?

Message: *Manufacturing still takes 45 days, exactly as in 2018; construction went from 40 to 33.*

| Visual | Question it answers | Measures | By |
|---|---|---|---|
| Bar chart, sorted | In which sector is the wait longest? | Median Days | Sector[Sector] (without Unknown) |
| Table | What does it cost per £1 million owed? | Median Days, Extra Days, Financing Cost per £1m | Sector[Sector] |

## 3. Can a slowdown be seen coming?

Message: *About one in five companies that suddenly pay 10 or more days faster slow down again in the next report: a return to habit, not a new decline.*

| Visual | Question it answers | Measures | By |
|---|---|---|---|
| Bar chart | What happens after a sudden change? | Slowdown Risk | Last Change[Last Change] (without "Not known") |
| Line chart | Is that true every year? | Slowdown Risk | Year[Year] 2019-2025, legend Last Change |
| Bar chart | Does an unsteady history matter too? | Slowdown Risk | Swing Band[Swing Band] (without "Fewer than four reports") |
