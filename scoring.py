"""Compatibility scores. Every function returns a full (NTU x Exchange) matrix at
once using numpy, so there are no slow nested Python loops."""
import numpy as np
import pandas as pd

import config


def year_scores(ntu_years, ex_years):
    def to_num(s):
        nums = pd.to_numeric(s.astype(str).str.extract(r"(\d+)")[0], errors="coerce")
        return nums.fillna(config.DEFAULT_YEAR).to_numpy()

    diff = np.abs(to_num(ntu_years)[:, None] - to_num(ex_years)[None, :])
    return np.select([diff == 0, diff == 1, diff == 2], [10, 7, 4], default=1).astype(float)


def school_scores(ntu_schools, ex_schools, table):
    r = table.index.get_indexer(ntu_schools)
    c = table.columns.get_indexer(ex_schools)

    for label, names, idx in (("NTU", ntu_schools, r), ("Exchange", ex_schools, c)):
        unknown = sorted({n for n, i in zip(names, idx) if i < 0})
        if unknown:
            print(f"WARNING: {label} schools not in score table (using default "
                  f"{config.DEFAULT_SCHOOL_SCORE}): {unknown}")

    out = np.full((len(r), len(c)), float(config.DEFAULT_SCHOOL_SCORE))
    ok_r, ok_c = r >= 0, c >= 0
    out[np.ix_(ok_r, ok_c)] = table.to_numpy(float)[np.ix_(r[ok_r], c[ok_c])]
    return out


def interest_scores(ntu_interests, ex_interests):
    """0 shared interests -> 1, 1 -> 4, 2 -> 7, 3 -> 10 (via a multi-hot matrix product)."""
    ntu_interests, ex_interests = list(ntu_interests), list(ex_interests)
    vocab = {v: i for i, v in enumerate(sorted({x for lst in ntu_interests + ex_interests for x in lst}))}

    def multi_hot(rows):
        m = np.zeros((len(rows), len(vocab)), dtype=np.int32)
        for r, lst in enumerate(rows):
            for x in set(lst):
                m[r, vocab[x]] = 1
        return m

    overlap = multi_hot(ntu_interests) @ multi_hot(ex_interests).T
    return np.array([1, 4, 7, 10], dtype=float)[np.minimum(overlap, 3)]


def hall_scores(ntu_halls, ex_halls):
    zones = config.HALL_ZONES
    a, b = np.asarray(list(ntu_halls), dtype=str), np.asarray(list(ex_halls), dtype=str)
    za = np.array([zones.get(h, h) for h in a])
    zb = np.array([zones.get(h, h) for h in b])

    known = (a[:, None] != "") & (b[None, :] != "")
    same_hall = a[:, None] == b[None, :]
    same_zone = za[:, None] == zb[None, :]
    return np.select(
        [~known, same_hall, same_zone],
        [config.HALL_UNKNOWN, config.HALL_SAME, config.HALL_SAME_ZONE],
        default=config.HALL_DIFFERENT,
    ).astype(float)


def compatibility_matrix(ntu, ex, school_table):
    """Weighted score for every NTU x Exchange pair (higher = better match)."""
    parts = {
        "year": year_scores(ntu["year"], ex["year"]),
        "school": school_scores(ntu["school"].str.lower(), ex["school"].str.lower(), school_table),
        "interest": interest_scores(ntu["interests"], ex["interests"]),
    }
    if (ntu["hall"] != "").any() and (ex["hall"] != "").any():
        parts["hall"] = hall_scores(ntu["hall"], ex["hall"])
    else:
        print("No hall data on both forms - matching without the hall component.")

    weights = {k: config.WEIGHTS[k] for k in parts}
    total = sum(weights.values())
    return sum(weights[k] * parts[k] for k in parts) / total
