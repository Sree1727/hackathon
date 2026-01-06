from rapidfuzz import fuzz

def fuzzy_score(a, b):
    return fuzz.token_set_ratio(a, b)
