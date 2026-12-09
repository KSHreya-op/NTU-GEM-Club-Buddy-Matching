"""GEM Buddy Matchmaking - run with:  python main.py"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import config
from loader import load_school_table, load_students
from matching import match
from scoring import compatibility_matrix


def build_results(ntu, ex, pairs):
    i = np.array([p[0] for p in pairs], dtype=int)
    j = np.array([p[1] for p in pairs], dtype=int)
    e, n = ex.iloc[j].reset_index(drop=True), ntu.iloc[i].reset_index(drop=True)

    res = pd.DataFrame({
        "ExchangeName": e["name"], "ExchangeEmail": e["email"],
        "ExchangeTelegram": e["telegram"], "ExchangeGender": e["gender"],
        "NTUBuddyName": n["name"], "NTUBuddyEmail": n["email"],
        "NTUBuddyTelegram": n["telegram"], "NTUGender": n["gender"],
        "MatchScore": np.round([p[2] for p in pairs], 2),
    })
    if (ntu["hall"] != "").any() and (ex["hall"] != "").any():
        res["ExchangeHall"], res["NTUHall"] = e["hall"], n["hall"]
    return res.sort_values(["ExchangeName", "NTUBuddyName"]).reset_index(drop=True)


def build_unmatched(ntu, ex, pairs):
    left_ntu = ntu.drop(index={p[0] for p in pairs})
    left_ex = ex.drop(index={p[1] for p in pairs})
    cols = ["name", "email", "telegram", "gender"]
    return pd.concat([left_ntu[cols].assign(Type="NTU"),
                      left_ex[cols].assign(Type="Exchange")], ignore_index=True)


def main():
    ap = argparse.ArgumentParser(description="GEM Buddy matchmaking")
    ap.add_argument("--data-dir", type=Path, default=config.DATA_DIR)
    ap.add_argument("--out-dir", type=Path, default=config.OUTPUT_DIR)
    args = ap.parse_args()

    ntu = load_students(args.data_dir / config.NTU_FILE, "NTU")
    ex = load_students(args.data_dir / config.EXCHANGE_FILE, "Exchange")
    table = load_school_table(args.data_dir / config.SCHOOL_SCORES_FILE)
    print(f"Loaded {len(ntu)} NTU and {len(ex)} Exchange students.")

    score = compatibility_matrix(ntu, ex, table)
    pairs = match(score, ntu["gender"], ex["gender"])

    results = build_results(ntu, ex, pairs)
    unmatched = build_unmatched(ntu, ex, pairs)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_path = args.out_dir / config.OUTPUT_FILE
    with pd.ExcelWriter(out_path) as xl:
        results.to_excel(xl, sheet_name="Matches", index=False)
        unmatched.to_excel(xl, sheet_name="Unmatched", index=False)

    print(f"Matched pairs: {len(results)} | average score: {results['MatchScore'].mean():.2f}")
    print(f"Unmatched: {len(unmatched)} (see 'Unmatched' sheet - usually a gender with "
          f"no counterpart on the other form)")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
