# FlyArystan — online check-in in the app as the bottleneck

DA Project 2, Task 2 (B2B bottleneck). Own bottleneck, not from the brief list: since 2023-08-03 airport check-in is paid,
so the free path is online check-in / boarding pass in the app. Do app reviews show this step is a pain point?

**Result (α = 0.05):**
| | H0 | p | Decision |
|---|---|---|---|
| H0-1 | 1–2★ share is the same for check-in and other reviews (77% vs 54%) | 4e-06 | rejected |
| H0-2 | check-in share is the same before/after 2023-08-03 (6.4% vs 15.0%) | 2e-06 | rejected |
| H0-3 | reply share is the same for check-in and other reviews (19% vs 22%) | 0.54 | not rejected |

## Files
| File | What |
|---|---|
| `data_raw.csv` | 1,213 Google Play reviews as collected, personal data masked |
| `data_clean.csv` | cleaned table, 18 columns, no free text |
| `analysis.ipynb` | cleaning, rule check, tests, figure, bias check (executed) |
| `data_note.pdf` | 1-page data note |
| `memo.pdf` | 1-page memo |
| `hypotheses.md` | hypotheses fixed before the analysis |
| `sources.md` | data source + 6 public sources on paid check-in |
| `data_dictionary.md` | columns of data_clean.csv |
| `test_results.csv`, `cleaning_log.csv`, `checkin_reviews.png` | outputs of the notebook |
| `collect_reviews.py`, `mask_raw.py`, `make_notebook.py`, `make_pdfs.py` | scripts |
| `DejaVuSans*.ttf` | font for Cyrillic in the PDFs |

## Reproduce
```
pip install google-play-scraper pandas scipy matplotlib nbformat nbconvert ipykernel reportlab
python collect_reviews.py   # new raw file (Google returns the current set of reviews)
python mask_raw.py          # -> data_raw.csv
python make_notebook.py     # -> analysis.ipynb, data_clean.csv, test_results.csv, figure
python make_pdfs.py         # -> data_note.pdf, memo.pdf
```
