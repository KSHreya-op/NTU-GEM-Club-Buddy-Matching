# GEM Buddy Matchmaking

Pairs NTU students with exchange students using year, school, shared interests and
hall. Built by GEM Club EXCO (originally in MATLAB, now Python).

## Quick start

```bash
pip install -r requirements.txt
```

1. Export the two Google Form responses as CSV into `data/` and name them
   `NTU CSV.csv` and `EX CSV.csv` (or change the names in `config.py`).
2. Run:
   ```bash
   python main.py
   ```
3. Open `output/Buddy_Match_Results.xlsx`:
   - **Matches** - one row per pair, with a match score
   - **Unmatched** - anyone who couldn't be paired (handle these manually)

## How it works

Each pair gets a score out of 10: a weighted mix of year, school, interests and hall
(weights in `config.py`). Then everyone is matched **at once** to maximise total
compatibility, rather than one pair at a time.

- Matches are **same-gender only**.
- The larger side gets one buddy each; the smaller side shares them out evenly
  (nobody gets a 2nd buddy until everyone has one).
- If the hall column is missing, matching still runs without it.

## Starting a new batch

Everything lives in `config.py`:

- Form question wording changed? Add the new header to `COLUMNS`.
- Want to weight things differently? Edit `WEIGHTS`.
- Hall scoring / grouping nearby halls: `HALL_*` settings.
- New school added? Add a row **and** column in `data/school_scores.csv`.

## Files

| File | Purpose |
|---|---|
| `config.py` | all settings |
| `loader.py` | reads and cleans the CSVs |
| `scoring.py` | compatibility scores |
| `matching.py` | the assignment algorithm |
| `main.py` | runs everything and writes the Excel file |

## Privacy

`data/` and `output/` are git-ignored because they contain personal information.
Never commit form exports or results.
