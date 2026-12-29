"""Resolve app-store identifiers and query Apple's public app catalog."""

import argparse
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

ANDROID_ID = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+")
APPLE_ID = re.compile(r"(?:id)?([1-9][0-9]*)")
COUNTRY = re.compile(r"[a-z]{2}")


def parse_identifier(value):
    value = value.strip()
    if value.startswith(("http://", "https://")):
        url = urlparse(value)
        if url.hostname == "play.google.com":
            value = parse_qs(url.query).get("id", [""])[0]
        elif url.hostname in {"apps.apple.com", "itunes.apple.com"}:
            value = url.path.rstrip("/").split("/")[-1]
        else:
            raise ValueError("Use an official Google Play or Apple App Store URL.")
    m = APPLE_ID.fullmatch(value)
    if m:
        return "ios", m.group(1)
    if ANDROID_ID.fullmatch(value):
        return "android", value
    raise ValueError("Enter a numeric App Store ID, Android package, or official store URL.")


def store_url(platform, app_id, country):
    if not COUNTRY.fullmatch(country.lower()):
        raise ValueError("Country must be a two-letter ISO storefront code.")
    if platform == "ios":
        return f"https://apps.apple.com/{country.lower()}/app/id{app_id}"
    return "https://play.google.com/store/apps/details?" + urlencode(
        {"id": app_id, "hl": "en", "gl": country.upper()}
    )


def ios_metadata(app_id, country, fetch=None):
    """Look up one exact app; no guessing or promotional asset downloads."""
    fetch = urlopen if fetch is None else fetch
    query = urlencode({"id": app_id, "country": country.upper(), "entity": "software"})
    request = Request("https://itunes.apple.com/lookup?" + query,
                      headers={"Accept": "application/json", "User-Agent": "AppDetailsLookup/1.0"})
    with fetch(request, timeout=15) as response:
        payload = json.loads(response.read(2_000_000))
    results = payload.get("results", [])
    match = next((item for item in results if str(item.get("trackId")) == app_id
                  and item.get("kind") == "software"), None)
    if match is None:
        return {"status": "not_found", "platform": "ios", "app_id": app_id,
                "country": country.upper(), "store_url": store_url("ios", app_id, country)}
    keys = {"name": "trackName", "developer": "artistName",
            "bundle_id": "bundleId", "category": "primaryGenreName",
            "rating": "averageUserRating", "rating_count": "userRatingCount",
            "version": "version", "latest_release": "currentVersionReleaseDate",
            "price": "formattedPrice", "minimum_os": "minimumOsVersion",
            "file_size_bytes": "fileSizeBytes"}
    return {"status": "found", "platform": "ios", "app_id": app_id,
            "country": country.upper(), "store_url": store_url("ios", app_id, country),
            **{field: match.get(key) for field, key in keys.items()}}


def lookup(value, country="US"):
    platform, app_id = parse_identifier(value)
    url = store_url(platform, app_id, country)
    if platform == "android":
        return {"status": "listing_link_only", "platform": platform, "app_id": app_id,
                "country": country.upper(), "store_url": url,
                "note": "Listing must be opened manually; this is not a verified metadata result."}
    return ios_metadata(app_id, country)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier", help="App Store numeric ID, Android package ID, or official listing URL")
    parser.add_argument("--country", default="US", help="Two-letter storefront code (default: US)")
    args = parser.parse_args()
    try:
        result = lookup(args.identifier, args.country)
    except (HTTPError, URLError, TimeoutError, ValueError, OSError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] != "not_found" else 2


if __name__ == "__main__":
    raise SystemExit(main())
