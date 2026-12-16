# Product Intelligence Hub

Personal product-management workspace for the user's product scope: Sepet öncesi adım, across Panel and Storefront.

## Modules
- Yönetim Merkezi: active initiatives, risks, signals and quick actions.
- Roadmap & Q Takibi: independent initiative tracking by quarter, product surface, status, progress and target date.
- Türkiye & Global Benchmark: RSS signal collection with source links.
- AI Fırsat Merkezi: transparent preliminary score based on merchant impact, strategic fit, evidence and effort.
- Raporlama: on-demand 10-day status report generated from workspace data.
- Entegrasyonlar: optional Jira placeholder; Jira is not connected and no Jira authorization or API calls are performed.

## Benchmark automation
- GitHub Actions checks daily at 08:00 Europe/Istanbul.
- Collector skips a scan until 10 days have elapsed since the last successful scan.
- Manual workflow dispatch supports force_scan=true to ignore the interval.
- Data is stored in data/benchmarks.json.

## Publish with GitHub Pages
1. Open Settings > Pages.
2. Select Deploy from a branch, branch main, folder /(root).
3. Save. The dashboard will be available at the repository's GitHub Pages URL.

## Workspace persistence and limitations
- Roadmap and opportunity edits are stored in browser localStorage in this MVP. They are not synced between devices and can be lost if browser data is cleared.
- Benchmark collection uses Google News RSS. It is signal discovery, not a verified competitive analysis.
- The assistant/report generation is rule-based; no LLM analysis is connected yet.
- Reports are generated on demand in the dashboard; no email or Slack notification is sent.
- No API keys or credentials are embedded in the frontend.
