def llm_match(client_a: str, client_b: str) -> bool:
    """
    TEMPORARY heuristic LLM matcher.
    Replace with real LLM later.

    Returns True if likely same company.
    """

    a = client_a.upper()
    b = client_b.upper()

    # Simple semantic heuristics
    keywords = [
        "INSURANCE",
        "TECHNOLOGIES",
        "SOLUTIONS",
        "SERVICES",
        "CAPITAL",
        "HOLDINGS"
    ]

    # If major keyword overlap exists, assume same
    overlap = sum(1 for k in keywords if k in a and k in b)

    return overlap >= 1
