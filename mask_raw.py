"""Mask personal data inside texts. Usage: python mask_raw.py raw_reviews_2026-12-11.csv data_raw.csv
- phone numbers, e-mails -> [number] / [email]
- booking codes (6 capital letters/digits with both) -> [booking]
- support agent first names signed in brackets at the end of company replies, e.g. "(Дамира)" -> "(agent)" """
import re, sys
import pandas as pd
PHONE = re.compile(r"(?:\+?\d[\d\s\-()]{8,}\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PNR = re.compile(r"\b(?=[A-Z0-9]{6}\b)(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{6}\b")
AGENT = re.compile(r"\(([А-ЯЁA-Z][а-яёa-z]+)\)\s*$")
raw = pd.read_csv(sys.argv[1], dtype=str)
def m(s):
    if not isinstance(s, str): return s
    return PNR.sub("[booking]", PHONE.sub("[number]", EMAIL.sub("[email]", s)))
before = raw["content"].copy(); rb = raw["reply_content"].copy()
raw["content"] = raw["content"].map(m)
raw["reply_content"] = raw["reply_content"].map(lambda s: AGENT.sub("(agent)", m(s).strip()) if isinstance(s, str) else s)
raw.to_csv(sys.argv[2], index=False)
print("masked review texts:", int((before.fillna("") != raw["content"].fillna("")).sum()),
      "| masked replies:", int((rb.fillna("").str.strip() != raw["reply_content"].fillna("")).sum()))
