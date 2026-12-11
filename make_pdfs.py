"""Build data_note.pdf and memo.pdf (one page each). Numbers are read from the data so they match the notebook."""
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
pdfmetrics.registerFont(TTFont("DV", "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB", "DejaVuSans-Bold.ttf"))
T = ParagraphStyle("t", fontName="DVB", fontSize=13, leading=16, spaceAfter=4)
H = ParagraphStyle("h", fontName="DVB", fontSize=9.5, leading=12, spaceBefore=5)
B = ParagraphStyle("b", fontName="DV", fontSize=8.4, leading=10.6)
doc = lambda f: SimpleDocTemplate(f, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=12*mm, bottomMargin=10*mm)

c = pd.read_csv("data_clean.csv"); r = pd.read_csv("test_results.csv").set_index("hypothesis")
nci = int(c.topic_checkin.sum()); neg = c.groupby("topic_checkin").is_negative.mean()
per = c.groupby("period").topic_checkin.mean(); nper = c.period.value_counts()
rep = c.groupby("topic_checkin").has_reply.mean()
bug = c[(c.topic_checkin == 1) & (c.topic_app_bug == 1)]
lang = c.lang.value_counts(); recent = int((c.year >= 2025).sum())

# ---------- data note
s = [Paragraph("Data note — FlyArystan app reviews (Google Play)", T),
     Paragraph("DA Project 2, Task 2 · company: FlyArystan (low-cost airline, Kazakhstan) · bottleneck: check-in / boarding pass in the app", B)]
def sec(h, txt): s.extend([Paragraph(h, H), Paragraph(txt, B)])
sec("Sources", "Google Play reviews of the FlyArystan app, https://play.google.com/store/apps/details?id=kz.flyarystan , "
    "downloaded 2026-12-11 with the open-source <i>google-play-scraper</i> package (collect_reviews.py; languages ru/kk/en, "
    "countries kz/ru/us; every review Google served). Background on paid airport check-in (since 2023-08-03): "
    "flyarystan.com/en/check-in, NUR.KZ, Sputnik Kazakhstan, The Astana Times, Kapital.kz, BES.media — full links in sources.md.")
sec("What is in the data", f"{len(c):,} reviews (ru {lang.get('ru',0):,}, en {lang.get('en',0)}, kk {lang.get('kk',0)}), "
    f"{c.review_date.min()} – {c.review_date.max()}. Per review: date, star rating 1–5, helpful votes, app version, review text, "
    "company reply and reply date. Derived: target is_negative (1–2★), topic flags (check-in; exploratory: app bug, fee, delay) "
    f"from fixed keyword rules, has_reply, reply time in hours, period before/after 2023-08-03. {nci} reviews are about check-in. "
    "Files: data_raw.csv (as collected, personal data masked), data_clean.csv (18 columns, no free text), dictionary in data_dictionary.md.")
sec("Cleaning", "Duplicates by review_id: 0. Bad dates or scores: 0. Types set (dates, integers). Missing app version → 'unknown'. "
    "No company reply → reply_hours empty. Reply dated before the (edited) review (12) → reply_hours empty. "
    "Outliers: thumbs_up, text length and reply time are skewed; real values, kept (tests use shares, not means). "
    "Masking: e-mails, phones and booking codes → [email]/[number]/[booking]; agent first names at the end of 198 replies → (agent).")
sec("What is missing", "No passenger, flight, route or booking fields: the topic of a review is inferred from its words. "
    f"The sample is small and old-heavy: only {recent} reviews are from 2025–2026, and the company stopped replying in 2022. "
    "Reviews hidden by Google are not visible; no App Store reviews. The keyword rule is imperfect: a hand check of 30 flagged "
    "reviews found 22 (73%) really about flight check-in or the boarding pass; most errors are account sign-up "
    "(«регистрация» = both). A stricter rule without sign-up words gives the same conclusions.")
sec("Bias check", "Reviewers are self-selected (angry and very happy users write more), so shares describe reviewers, not all passengers. "
    "The app also sells tickets, so many reviews are about the app in general. Before/after compares two time ranges in which other "
    "things also changed (COVID recovery 2020–21, new app versions), so H0-2 shows a change, not its cause. "
    "Kazakh reviews are few (33), so the result is mostly about Russian-speaking users.")
sec("Must not be used for", "Estimating the real share of passengers who fail check-in or pay the airport fee; judging individual "
    "employees (agent names removed); identifying any person (author names were never stored); claims about iOS users.")
doc("data_note.pdf").build(s)

# ---------- memo
rows = [
 ("Problem", "Since 3 Aug 2023 FlyArystan charges for check-in at the airport (2,000 KZT domestic). Free check-in is only online, "
             "mostly through the app. If the app step fails, passengers pay or queue. Is online check-in a bottleneck?"),
 ("Bottleneck", "Own choice (not in the brief): online check-in → boarding pass in the FlyArystan app, the last step before the airport. "
                "Supported by 6 public sources (sources.md)."),
 ("H1", "Reviews about check-in are more often negative (1–2★) than other reviews of the app."),
 ("H0", "The share of 1–2★ reviews is the same for check-in reviews and other reviews."),
 ("Result", f"Check-in reviews {neg[1]:.0%} negative vs other {neg[0]:.0%} (χ² = {r.loc['H0-1','statistic']}, p = {r.loc['H0-1','p_value']:.0e}; "
            f"{nci} vs {len(c)-nci:,} reviews) → <b>H0 rejected</b>. "
            f"H0-2: check-in share {per['before_paid_checkin']:.1%} before vs {per['after_paid_checkin']:.1%} after paid airport check-in "
            f"(p = {r.loc['H0-2','p_value']:.0e}) → rejected: the topic grew. "
            f"H0-3: the company answered {rep[1]:.0%} of check-in vs {rep[0]:.0%} of other reviews, p = {r.loc['H0-3','p_value']:.2f} → not rejected; "
            f"no replies at all since 2022. Exploratory: check-in + app error reviews are {bug.is_negative.mean():.0%} negative (n = {len(bug)})."),
 ("Advice", "Fix the check-in flow before charging for the fallback: test online check-in and boarding-pass download on each app "
            "release, show a clear error with a free alternative (web / e-mail boarding pass), do not charge the airport fee when the "
            "app failed, and reply to check-in reviews again. KPI: monthly share of 1–2★ check-in reviews and of check-ins done online."),
]
s = [Paragraph("Memo — FlyArystan: online check-in in the app as the bottleneck", T),
     Paragraph(f"DA Project 2, Task 2 · data: {len(c):,} Google Play reviews of the FlyArystan app, collected 2026-12-11 · α = 0.05", B), Spacer(1, 4)]
t = Table([[Paragraph(f"<b>{x}</b>", B), Paragraph(y, B)] for x, y in rows], colWidths=[28*mm, 152*mm])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.4, "#888888"),
                       ("BACKGROUND", (0, 0), (0, -1), "#eef2f5"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
s += [t, Spacer(1, 6), Image("checkin_reviews.png", width=180*mm, height=65*mm),
      Paragraph(f"Limits: small sample ({recent} reviews in 2025–26), keyword rule 73% precise, reviewers ≠ all passengers.", B)]
doc("memo.pdf").build(s)
print("written data_note.pdf, memo.pdf")
