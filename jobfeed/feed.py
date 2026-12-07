"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city names and known aliases without depending on input case."""
    if city is None:
        return None
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    e = str(experience).casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    return min((float(n) for n in nums), default=None)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common tracking query parameters before comparing job URLs."""
    if not url:
        return ""
    parts = urlsplit(str(url).strip())
    tracking_names = {"ref", "referrer", "source", "fbclid", "gclid"}
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.casefold().startswith("utm_") and key.casefold() not in tracking_names
    ]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), parts.path.rstrip("/"), urlencode(sorted(query)), ""))


def dedupe(jobs):
    """Remove duplicate posts (same company, title, city and canonical URL)."""
    seen, out = set(), []
    for job in jobs:
        key = (
            str(job.get("company", "")).strip().casefold(),
            str(job.get("title", "")).strip().casefold(),
            normalize_city(job.get("city", "")).casefold(),
            _canonical_url(job.get("url")),
        )
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    """Return deduplicated fresher jobs with normalized city names."""
    return [dict(job, city=normalize_city(job.get("city", "")))
            for job in dedupe(jobs) if is_fresher(job)]


def _posted_key(job):
    """Sort valid ISO dates newest-first; missing/invalid dates go last."""
    value = str(job.get("posted_on", ""))
    try:
        return value  # ISO YYYY-MM-DD sorts chronologically as text.
    except (TypeError, ValueError):
        return ""


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title text, then return newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", ""))) for job in dedupe(jobs)
    ]

    if city is not None and str(city).strip():
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results
                   if normalize_city(job.get("city", "")).casefold() == wanted_city]

    if role_contains is not None and str(role_contains).strip():
        needle = str(role_contains).strip().casefold()
        results = [job for job in results
                   if needle in str(job.get("title", "")).casefold()]

    return sorted(results, key=_posted_key, reverse=True)
