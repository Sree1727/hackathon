def normalize_client_name(series):
    return (
        series
        .str.upper()
        .str.strip()
        .str.replace(r"\(.*?\)", "", regex=True)
        .str.replace(r"\b(PVT|PRIVATE|LTD|LIMITED|INC|LLC)\b", "", regex=True)
        .str.replace(r"[^\w\s]", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
