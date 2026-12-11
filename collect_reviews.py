"""Collect public Google Play reviews of the FlyArystan app (kz.flyarystan). Run 2026-12-11.
Author names and avatars are not stored (no personal data)."""
import csv, time, datetime as dt
from google_play_scraper import reviews, Sort
APP = "kz.flyarystan"
OUT = f"raw_reviews_{dt.date.today()}.csv"
COLS = ["review_id", "lang", "country", "at", "score", "thumbs_up", "app_version", "content", "reply_content", "replied_at"]
rows, seen = [], set()
for lang, country in [("ru", "kz"), ("kk", "kz"), ("en", "kz"), ("ru", "ru"), ("en", "us")]:
    token = None
    for _ in range(100):
        res, token = reviews(APP, lang=lang, country=country, sort=Sort.NEWEST, count=200, continuation_token=token)
        new = 0
        for r in res:
            if r["reviewId"] in seen: continue
            seen.add(r["reviewId"]); new += 1
            rows.append({"review_id": r["reviewId"], "lang": lang, "country": country, "at": r["at"], "score": r["score"],
                         "thumbs_up": r["thumbsUpCount"], "app_version": r.get("reviewCreatedVersion"),
                         "content": r["content"], "reply_content": r.get("replyContent"), "replied_at": r.get("repliedAt")})
        print(lang, country, len(rows), res[-1]["at"] if res else "-", "new", new, flush=True)
        if not res or token is None: break
        time.sleep(2)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
print("saved", OUT, len(rows))
