# App Details Lookup

A small Python utility to resolve official app-store listing links and retrieve selected public iOS catalog metadata. The initial version is intentionally limited to supported store information rather than estimates of audience or advertising performance.

## Supported inputs

- Apple App Store numeric ID or official listing URL
- Android package ID or official Google Play listing URL

| Platform | Current output |
| --- | --- |
| iOS | Exact ID-based lookup through Apple's documented catalog endpoint. Selected fields: title, developer, bundle ID, genre, rating and rating count, version, release date, price, minimum OS, size and listing URL when provided. |
| Android | Canonical Google Play listing URL. Metadata is not scraped or inferred. Open the listing to verify it. |

## Usage

Requires Python 3.10+; no third-party package or API key is needed.

```bash
python app_details.py 284910350 --country US
python app_details.py com.example.app --country IN
python -m unittest -v
```

Results are JSON. Missing fields are returned as null rather than guessed. A storefront-specific missing listing is reported as not found.

## Sources and limits

- [Apple iTunes Search API: lookup examples](https://developer.apple.com/library/archive/documentation/AudioVideo/Conceptual/iTuneSearchAPI/LookupExamples.html)
- Official Google Play listing URLs

Use the relevant storefront and comply with service terms and limits. This is a single-lookup utility, not a bulk marketing or scraping service. It does not retrieve promotional artwork, user records, ad SDKs, DAU, MAU, install estimates or verified monetization details.

Offline checks cover identifier validation, exact matching, missing fields and unsupported/invalid inputs. Live availability depends on the relevant storefront.
