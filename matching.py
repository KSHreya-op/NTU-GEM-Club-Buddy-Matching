"""Optimal buddy assignment.

The old version was greedy (best pair first), which can leave late students with
terrible matches. This solves the whole problem at once (Hungarian algorithm), so the
TOTAL compatibility is as high as possible, while still:
  * matching within the same gender,
  * giving every student on the larger side exactly one buddy,
  * spreading buddies evenly on the smaller side (nobody gets 2 until all have 1).
"""
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

import config


def _match_group(sub, n_idx, e_idx):
    n, m = sub.shape
    ntu_is_larger = n >= m
    mat = sub if ntu_is_larger else sub.T   # rows = larger side, cols = smaller side
    big, small = mat.shape
    cap = math.ceil(big / small)

    # One copy of each small-side student per "slot"; later slots cost extra.
    cost = np.hstack([-mat + k * config.FAIRNESS_PENALTY for k in range(cap)])
    rows, cols = linear_sum_assignment(cost)

    pairs = []
    for r, c in zip(rows, cols % small):
        i, j = (n_idx[r], e_idx[c]) if ntu_is_larger else (n_idx[c], e_idx[r])
        pairs.append((i, j, mat[r, c]))
    return pairs


def match(score, ntu_gender, ex_gender):
    """Return a list of (ntu_index, exchange_index, score)."""
    ntu_gender, ex_gender = np.asarray(ntu_gender), np.asarray(ex_gender)
    pairs = []
    for g in sorted(set(ntu_gender) & set(ex_gender)):
        n_idx = np.flatnonzero(ntu_gender == g)
        e_idx = np.flatnonzero(ex_gender == g)
        pairs += _match_group(score[np.ix_(n_idx, e_idx)], n_idx, e_idx)
    return pairs
