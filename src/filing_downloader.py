def build_local_path(acquirer: str, target: str, form_type: str,
                      filing_url: str) -> Path:
    """
    Deterministic local filename, e.g.:
    data/raw_filings/ACQUIRER_TARGET_S-4_0001185185-26-000166.htm

    Pulls the accession number from the EDGAR URL path itself
    (the 18-digit folder segment, e.g. .../data/1419275/000118518526000166/...)
    rather than assuming a dashed format — EDGAR document URLs do not
    include dashes in that segment.
    """
    acc_match = re.search(r"/(\d{18})/", filing_url or "")
    accession = acc_match.group(1) if acc_match else None

    if not accession:
        # Fallback: hash the full URL so we NEVER silently collapse two
        # different filings into the same filename just because we
        # couldn't parse an accession number.
        import hashlib
        accession = hashlib.sha1((filing_url or "").encode()).hexdigest()[:12]

    acquirer_slug = _slugify(acquirer)
    target_slug = _slugify(target)
    form_slug = _slugify(form_type or "UNKNOWN")

    filename = f"{acquirer_slug}_{target_slug}_{form_slug}_{accession}.htm"
    return RAW_FILINGS_DIR / filename