#!/usr/bin/env python3
import hashlib, json, os, re, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "data/benchmarks.json"
QUERIES = [
    '"Shopify" (AI OR checkout OR search OR product update OR agent)',
    '"BigCommerce" (AI OR ecommerce OR product update OR checkout)',
    '"WooCommerce" (AI OR checkout OR product update OR merchant)',
    '"Adobe Commerce" (AI OR product update OR checkout)',
    '"commercetools" (AI OR commerce OR product release)',
    '"ikas" e-ticaret (yapay zeka OR ürün OR özellik OR güncelleme)',
    '"IdeaSoft" e-ticaret (yapay zeka OR ürün OR özellik OR güncelleme)',
    '"T-Soft" e-ticaret (yapay zeka OR ürün OR özellik OR güncelleme)',
    '"Ticimax" (ürün OR özellik OR yapay zeka OR güncelleme)',
    'Türkiye e-ticaret yazılımı platform güncelleme özellik',
    'ecommerce SaaS AI merchant tools product launch',
    'ecommerce personalization search discovery checkout product update',
]
TERMS = {
    "AI & Otomasyon": ["artificial intelligence", "generative ai", "ai agent", "copilot", "yapay zeka", "automation", "otomasyon", "agentic"],
    "Dönüşüm & Keşif": ["checkout", "conversion", "search", "discovery", "personalization", "kişiselleştirme", "filtreleme", "cart", "product recommendation"],
    "Merchant Deneyimi": ["merchant", "seller", "store owner", "dashboard", "panel", "merchant experience", "catalog management"],
    "Platform & Ekosistem": ["api", "integration", "app marketplace", "developer", "platform", "partner", "entegrasyon", "release"],
}
def clean(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", value or "")).strip()
def category(text):
    lower = text.lower()
    for name, words in TERMS.items():
        if any(word in lower for word in words):
            return name
    return "Platform & Ekosistem"
def fetch(query):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": query, "hl": "tr", "gl": "TR", "ceid": "TR:tr"})
    request = urllib.request.Request(url, headers={"User-Agent": "ProductIntelligenceHub/1.1"})
    root = ET.fromstring(urllib.request.urlopen(request, timeout=25).read())
    results = []
    for node in root.findall(".//item"):
        title, link = clean(node.findtext("title")), node.findtext("link", "")
        if not title or not link:
            continue
        try:
            published = parsedate_to_datetime(node.findtext("pubDate", "")).astimezone(timezone.utc).isoformat()
        except Exception:
            published = None
        results.append({"title": title, "url": link, "published_at": published,
                        "source": clean(node.findtext("source", "")) or "Google News",
                        "summary": clean(node.findtext("description", ""))[:360]})
    return results
def main():
    try:
        old = json.loads(STORE.read_text("utf-8"))
    except Exception:
        old = {"items": [], "last_scan": None}
    now = datetime.now(timezone.utc)
    force = os.getenv("FORCE_SCAN", "false").lower() == "true"
    previous = old.get("last_scan")
    if previous and not force:
        try:
            last = datetime.fromisoformat(previous.replace("Z", "+00:00"))
            if now - last < timedelta(days=10):
                print("Skipping scan: 10-day interval has not elapsed.")
                return
        except Exception:
            pass
    seen = {item.get("fingerprint") for item in old.get("items", [])}
    fresh = []
    for query in QUERIES:
        try:
            for item in fetch(query):
                fingerprint = hashlib.sha256(item["url"].split("&")[0].lower().encode()).hexdigest()
                if fingerprint in seen:
                    continue
                seen.add(fingerprint)
                text = item["title"] + " " + item["summary"]
                item["fingerprint"] = fingerprint
                item["category"] = category(text)
                hot = ["launch", "introducing", "new", "ai", "agent", "yapay zeka", "checkout", "automation", "release", "güncelleme"]
                item["priority"] = "Yüksek" if sum(word in text.lower() for word in hot) >= 2 else "Orta"
                item["summary"] = item["summary"] or "Yeni ürün/ekosistem sinyali. Ürün etkisini değerlendirmeden önce orijinal kaynağı incele."
                fresh.append(item)
        except Exception as error:
            print("RSS query failed:", query, str(error))
    items = (fresh + old.get("items", []))[:500]
    data = {"last_scan": now.isoformat(), "items": items, "scan_interval_days": 10}
    STORE.parent.mkdir(exist_ok=True)
    STORE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"Added {len(fresh)} new signals; total {len(items)}")
if __name__ == "__main__":
    main()
