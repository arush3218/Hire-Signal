from __future__ import annotations

from typing import Optional


def parse_seniority(title: Optional[str]) -> str:
    """Parse seniority from a job title string.

    Rules (applied in order):
      - contains "VP", "Head of", "Director"  → "lead"
      - contains "Senior", "Sr.", "Staff", "Principal", "Lead"           → "senior"
      - contains "Junior", "Jr.", "Associate", "Graduate", "Fresher"     → "entry"
      - contains "II", "III", "IV"            → "senior"
      - default                                   → "mid"

    Matching is case-insensitive and performs simple substring checks.
    """
    if not title:
        return "mid"
    t = title.lower()

    # Lead-level markers
    lead_markers = ("vp", "head of", "director")
    for m in lead_markers:
        if m in t:
            return "lead"

    # Senior markers
    senior_markers = ("senior", "sr.", "staff", "principal", "lead")
    for m in senior_markers:
        if m in t:
            return "senior"

    # Entry markers
    entry_markers = ("junior", "jr.", "associate", "graduate", "fresher")
    for m in entry_markers:
        if m in t:
            return "entry"

    # Roman numerals indicating level
    if " ii" in t or " iii" in t or " iv" in t or t.endswith(" ii") or t.endswith(" iii") or t.endswith(" iv"):
        return "senior"

    return "mid"


def parse_remote_type(location: Optional[str]) -> str:
    """Parse remote type from a location string.

    Rules:
      - contains "Remote"                     → "remote"
      - contains "Hybrid"                     → "hybrid"
      - no location or "Anywhere"             → "remote"
      - default                                 → "onsite"

    Matching is case-insensitive and uses substring checks.
    """
    if not location:
        return "remote"
    l = location.lower()
    if "remote" in l or "anywhere" in l:
        return "remote"
    if "hybrid" in l:
        return "hybrid"
    return "onsite"


if __name__ == "__main__":
    samples = [
        "Senior Data Engineer",
        "VP of Engineering",
        "Junior Analyst",
        "Data Scientist II",
        "Product Manager",
        None,
    ]
    for s in samples:
        print(s, "->", parse_seniority(s))

    locs = ["Remote", "Hybrid - 3 days", "New York, USA", "Anywhere", None]
    for loc in locs:
        print(repr(loc), "->", parse_remote_type(loc))
