"""
Settings for GEM Buddy Matchmaking.

Each new batch should only need changes in THIS file (plus new CSVs in data/).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"        # put the form CSVs here (they are git-ignored)
OUTPUT_DIR = ROOT / "output"    # results are written here (git-ignored)

NTU_FILE = "NTU CSV.csv"
EXCHANGE_FILE = "EX CSV.csv"
SCHOOL_SCORES_FILE = "school_scores.csv"
OUTPUT_FILE = "Buddy_Match_Results.xlsx"

# --------------------------------------------------------------------------
# Form columns. For each field, list every header it might appear under
# (NTU form and Exchange form can differ). The first one found is used.
# Extra spaces / non-breaking spaces in headers are ignored automatically.
# --------------------------------------------------------------------------
COLUMNS = {
    "email":    ["Email"],
    "name":     ["Full Name (as in NTU Matriculation Card)",
                 "Full Name (as in NTU Student Card)"],
    "matric":   ["Matriculation Number",
                 "NTU Matriculation Number (e.g. N1234567X)"],
    "contact":  ["Contact Number"],
    "telegram": ["Telegram Handle (without the @)"],
    "gender":   ["What is your gender?", "Gender"],
    "year":     ["What year are you in AY26/27?"],
    "school":   ["What school are you from?",
                 "What main academic school are you attached to?"],
    # TODO: replace with the real hall question text from your forms.
    "hall":     ["Which hall do you stay in?",
                 "Which hall are you staying in?"],
}
OPTIONAL_FIELDS = {"hall"}  # script still runs if these columns are missing

# Interest columns are found automatically: any column containing
# "1st choice", "2nd choice" or "3rd choice".

# --------------------------------------------------------------------------
# Scoring
# --------------------------------------------------------------------------
# Relative importance. They don't need to sum to 1. If hall data is missing,
# the hall weight is dropped and the rest are rescaled automatically.
WEIGHTS = {"year": 0.24, "school": 0.16, "interest": 0.40, "hall": 0.20}

DEFAULT_YEAR = 3            # used when a year can't be read (e.g. "Undergraduate")
DEFAULT_SCHOOL_SCORE = 2    # used when a school isn't in school_scores.csv

# Hall scores (0-10 scale)
HALL_SAME = 10
HALL_SAME_ZONE = 6
HALL_DIFFERENT = 3
HALL_UNKNOWN = 5            # either student is off-campus / left it blank

# Optional: group halls into zones so nearby halls score better than far ones.
# Names must be lower-case, numbered halls written as "hall 4".
# Example:
# HALL_ZONES = {"hall 1": "north", "hall 2": "north", "hall 6": "south"}
HALL_ZONES = {}

# --------------------------------------------------------------------------
# Matching
# --------------------------------------------------------------------------
# Extra cost for giving someone a 2nd, 3rd... buddy. Anything above the score
# range (10) means "everyone gets one buddy before anyone gets two".
FAIRNESS_PENALTY = 20
