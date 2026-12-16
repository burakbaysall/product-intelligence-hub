# Product Intelligence Hub

Responsive personal dashboard for ecommerce SaaS product and AI signals across Türkiye and global markets.

## Included
- Responsive dashboard in index.html
- RSS benchmark collector in scripts/collect.py
- Monthly GitHub Actions workflow on day 16 at 08:00 Europe/Istanbul (05:00 UTC)
- Manual scan via Actions > Monthly ecommerce benchmark > Run workflow
- URL-based deduplication and rolling archive (up to 500 signals)

## Publish with GitHub Pages
1. Open Settings > Pages.
2. Select Deploy from a branch, branch main, folder /(root).
3. Save. The dashboard will be available at the repository's GitHub Pages URL.

## Run a scan
Open Actions, choose Monthly ecommerce benchmark, and select Run workflow. The workflow fetches Google News RSS results and commits new records to data/benchmarks.json. Refresh the dashboard to load the updated data.

## Limitations
- Collector gathers and classifies public RSS headlines; it does not yet generate deep AI-written analysis or validated recommendations.
- RSS coverage can vary. Verify important claims at the original source.
- No API keys or credentials are embedded in the frontend.
- Enable Actions and allow workflow write permissions in repository settings if required.
