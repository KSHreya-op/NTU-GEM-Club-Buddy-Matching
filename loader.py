"""Reading and cleaning the form exports."""
import re

import pandas as pd

import config


def _tidy(text):
    return re.sub(r"\s+", " ", str(text)).strip()  # \s also covers \xa0


def normalise_hall(value):
    """'Hall of Residence 4', 'hall 4', '4' -> 'hall 4'. Off-campus/blank -> ''."""
    x = _tidy(value).lower()
    if x in {"", "nan", "na", "n/a", "nil", "none", "-", "off campus", "off-campus"}:
        return ""
    m = re.search(r"hall(?: of residence)?\s*(\d+)", x) or re.fullmatch(r"(\d+)", x)
    return f"hall {m.group(1)}" if m else x


def _find_column(df, candidates):
    lookup = {c.lower(): c for c in df.columns}
    for cand in candidates:
        hit = lookup.get(_tidy(cand).lower())
        if hit:
            return hit
    return None


def load_students(path, label):
    """Return a clean DataFrame with standard column names for one form."""
    df = pd.read_csv(path, dtype=str)
    df.columns = [_tidy(c) for c in df.columns]

    out = pd.DataFrame(index=df.index)
    for field, candidates in config.COLUMNS.items():
        col = _find_column(df, candidates)
        if col is None:
            if field in config.OPTIONAL_FIELDS:
                print(f"[{label}] No '{field}' column found - skipping it.")
                out[field] = ""
                continue
            raise KeyError(
                f"[{label}] Couldn't find a column for '{field}'. Tried: {candidates}\n"
                f"Columns in file: {list(df.columns)}\n"
                f"Fix: add the right header to COLUMNS in config.py"
            )
        out[field] = df[col].fillna("").map(_tidy)

    interest_cols = [c for c in df.columns
                     if re.search(r"\b(1st|2nd|3rd)\s*choice", c, re.I)]
    if not interest_cols:
        raise KeyError(f"[{label}] No interest columns ('1st choice' etc.) found.")
    out["interests"] = [
        [_tidy(v).lower() for v in row if isinstance(v, str) and _tidy(v)]
        for row in df[interest_cols].itertuples(index=False)
    ]

    out["email"] = out["email"].str.lower()
    out["gender"] = out["gender"].str.lower()
    out["hall"] = out["hall"].map(normalise_hall)

    out = out[out["email"] != ""]
    dupes = out["email"].duplicated(keep="last").sum()
    if dupes:
        print(f"[{label}] {dupes} duplicate email(s) - keeping each person's latest response.")
        out = out.drop_duplicates("email", keep="last")
    return out.reset_index(drop=True)


def load_school_table(path):
    table = pd.read_csv(path, index_col=0)
    table.index = [_tidy(x).lower() for x in table.index]      # rows = NTU schools
    table.columns = [_tidy(x).lower() for x in table.columns]  # cols = exchange schools
    return table
