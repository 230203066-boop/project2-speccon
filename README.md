# Plate queues at Almaty vehicle service centres
DA Project 2, Task 2 · Daryn Yerkinuly

Own bottleneck: getting a chosen licence plate at Almaty spetsCON after January 2026.
**The data is simulated** on public facts, see `data_note.pdf`.

## Possible reasons considered
1. Demand: many more requests after free plate choice.
2. Production: plates are not made in time.
3. Information: owners do not know whether the plate is ready. **(tested)**
4. Service: too few desks open.

Test 1 checks that the queue problem is real; test 2 checks reason 3.

## Files
- `memo.pdf` - 1-page result and advice
- `data_note.pdf` - sources, columns, cleaning, bias
- `data_raw.csv`, `data_clean.csv`
- `analysis.ipynb` - cleaning and tests
- `generate_data.py` - builds the raw data

Run: `python generate_data.py`, then all cells of `analysis.ipynb` (pandas, numpy, scipy, matplotlib).
