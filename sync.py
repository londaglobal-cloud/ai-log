"""저장소 내보내기 파일(한 줄에 문서 하나)을 days.json으로 바꾼다. 사용: python3 -I sync.py <파일> [<파일> ...]"""
import datetime, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "days.json")
KEYS = ("id", "cat", "figure", "figureNote", "title", "gist", "summary", "detail", "money", "idea", "caution",
        "source", "url", "author", "published", "originName", "originUrl", "art", "sales", "make", "biz")
days = {}
for path in sys.argv[1:]:
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        d = json.loads(line).get("data") or {}
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(d.get("date", ""))):
            continue
        day = {"date": d["date"], "note": d.get("note", ""),
               "items": [{k: x[k] for k in KEYS if k in x} for x in d.get("items") or []]}
        if d.get("digest"):
            day["digest"] = d["digest"]
        if (d.get("fx") or {}).get("rate"):
            day["fx"] = {"rate": d["fx"]["rate"], "date": d["fx"].get("date", d["date"])}
        if d.get("hot"):
            day["hot"] = [{"site": b.get("site", ""), "by": b.get("by", ""),
                           "items": [{k: x[k] for k in ("t", "url", "n", "g", "a") if k in x} for x in b.get("items") or []]}
                          for b in d["hot"]]
        days[d["date"]] = day
new = [days[k] for k in sorted(days, reverse=True)]
old = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else []
if not new or len(new) < len(old):
    sys.exit(f"중단: 새 날짜 {len(new)}개, 기존 {len(old)}개. 날짜가 줄어들면 덮어쓰지 않는다")
json.dump(new, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
kst = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
json.dump({"checkedAt": kst.strftime("%Y-%m-%d %H:%M"), "days": len(new), "latest": new[0]["date"]},
          open(os.path.join(here, "status.json"), "w"), ensure_ascii=False)
print("날짜", len(new), "개, 최신", new[0]["date"], "글", len(new[0]["items"]), "개")
