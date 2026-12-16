#!/usr/bin/env python3
import hashlib,json,re,urllib.parse,urllib.request,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from pathlib import Path
from email.utils import parsedate_to_datetime
ROOT=Path(__file__).resolve().parents[1]; STORE=ROOT/"data/benchmarks.json"
QUERIES=['"Shopify" (AI OR checkout OR search OR product update)','"BigCommerce" (AI OR ecommerce OR product update)','"WooCommerce" (AI OR checkout OR product update)','"ikas" e-ticaret (yapay zeka OR ürün OR özellik)','"T-Soft" e-ticaret (yapay zeka OR ürün OR özellik)','ecommerce SaaS AI merchant tools product launch','ecommerce personalization search discovery checkout product update']
TERMS={"AI & Otomasyon":["artificial intelligence","generative ai","ai agent","copilot","yapay zeka","automation","otomasyon"],"Dönüşüm & Keşif":["checkout","conversion","search","discovery","personalization","kişiselleştirme","filtreleme","cart"],"Merchant Deneyimi":["merchant","seller","store owner","dashboard","panel","merchant experience"],"Platform & Ekosistem":["api","integration","app marketplace","developer","platform","partner","entegrasyon"]}
def clean(s): return re.sub(r"\\s+"," ",re.sub(r"<[^>]+>"," ",s or "")).strip()
def category(t):
 for c,words in TERMS.items():
  if any(w in t.lower() for w in words): return c
 return "Platform & Ekosistem"
def fetch(q):
 url="https://news.google.com/rss/search?"+urllib.parse.urlencode({"q":q,"hl":"en-US","gl":"US","ceid":"US:en"})
 req=urllib.request.Request(url,headers={"User-Agent":"ProductIntelligenceHub/1.0"})
 root=ET.fromstring(urllib.request.urlopen(req,timeout=25).read()); out=[]
 for n in root.findall(".//item"):
  title=clean(n.findtext("title")); link=n.findtext("link",""); pub=n.findtext("pubDate",""); source=clean(n.findtext("source","")); desc=clean(n.findtext("description",""))
  if not title or not link: continue
  try: published=parsedate_to_datetime(pub).astimezone(timezone.utc).isoformat() if pub else None
  except Exception: published=None
  out.append({"title":title,"url":link,"published_at":published,"source":source or "Google News","summary":desc[:360]})
 return out
def main():
 try: old=json.loads(STORE.read_text("utf-8"))
 except Exception: old={"items":[],"last_scan":None}
 seen={x.get("fingerprint") for x in old.get("items",[])}; fresh=[]
 for q in QUERIES:
  try:
   for x in fetch(q):
    fp=hashlib.sha256((x["url"].split("&")[0] or x["title"]).lower().encode()).hexdigest()
    if fp in seen: continue
    seen.add(fp); t=x["title"]+" "+x["summary"]; x["fingerprint"]=fp; x["category"]=category(t)
    hot=["launch","introducing","new","ai","agent","yapay zeka","checkout","automation","release"]
    x["priority"]="Yüksek" if sum(w in t.lower() for w in hot)>=2 else "Orta"
    x["summary"]=x["summary"] or "Yeni ürün/ekosistem sinyali. Kaynağı inceleyerek ürün etkisini değerlendir."
    fresh.append(x)
  except Exception as e: print("RSS query failed:",q,str(e))
 items=(fresh+old.get("items",[]))[:500]; data={"last_scan":datetime.now(timezone.utc).isoformat(),"items":items}
 STORE.parent.mkdir(exist_ok=True); STORE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\\n","utf-8")
 print(f"Added {len(fresh)} new signals; total {len(items)}")
if __name__=="__main__": main()
