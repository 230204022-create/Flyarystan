"""Builds and executes analysis.ipynb (cleaning + 3 pre-registered tests)."""
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))
md("""# FlyArystan — is online check-in the bottleneck?
DA Project 2, Task 2. Data: all public Google Play reviews of the FlyArystan app (`kz.flyarystan`), collected 2026-12-11.
Hypotheses were fixed before this analysis (`hypotheses.md`). `data_raw.csv` = collected reviews with personal data masked
(`mask_raw.py`); this notebook builds `data_clean.csv` and runs the tests.""")
code("""import re, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
ALPHA = 0.05
POLICY = pd.Timestamp("2023-08-03")      # airport check-in became paid
CHECKIN = r"регистрац|check-in|check in|checkin|посадочн|boarding pass|тіркел"
APP_BUG = r"не работает|ошибк|error|вылета|глюч|лага|не грузит|не открыва|зависа|bug"     # exploratory
FEE = r"платн|доплат|штраф|сбор|комисс|заплат|fee"                                         # exploratory
DELAY = r"задерж|перенес|перенос|опозд|отмен|delay|cancel|кешік"                           # exploratory
log = []""")
md("## 1. Raw data")
code("""raw = pd.read_csv("data_raw.csv", dtype=str)
print(raw.shape); raw.head(3)""")
md("## 2. Cleaning")
code("""df = raw.copy(); n0 = len(df)
log.append(("raw rows", n0, ""))
df = df.drop_duplicates("review_id"); log.append(("duplicate review_id removed", n0 - len(df), "same review served twice"))
df["review_datetime"] = pd.to_datetime(df["at"], errors="coerce")
df["replied_datetime"] = pd.to_datetime(df["replied_at"], errors="coerce")
df["score"] = pd.to_numeric(df["score"], errors="coerce").astype("Int64")
df["thumbs_up"] = pd.to_numeric(df["thumbs_up"], errors="coerce").astype("Int64")
bad = df["review_datetime"].isna() | ~df["score"].between(1, 5)
log.append(("bad date or score removed", int(bad.sum()), "cannot be analysed")); df = df[~bad]
df["content"] = df["content"].fillna("").str.strip()
df["text_len"] = df["content"].str.len()
df["review_date"] = df["review_datetime"].dt.date.astype(str)
df["year"] = df["review_datetime"].dt.year
df["is_negative"] = (df["score"] <= 2).astype(int)
low = df["content"].str.lower()
df["topic_checkin"] = low.str.contains(CHECKIN).astype(int)
df["topic_app_bug"] = low.str.contains(APP_BUG).astype(int)
df["topic_fee"] = low.str.contains(FEE).astype(int)
df["topic_delay"] = low.str.contains(DELAY).astype(int)
df["app_version"] = df["app_version"].fillna("unknown")
df["app_major"] = df["app_version"].str.extract(r"^(\\d+)")[0].fillna("unknown")
df["has_reply"] = df["replied_datetime"].notna().astype(int)
df["reply_hours"] = (df["replied_datetime"] - df["review_datetime"]).dt.total_seconds() / 3600
neg = df["reply_hours"] < 0
log.append(("reply time < 0 set to missing", int(neg.sum()), "review edited after the reply"))
df.loc[neg, "reply_hours"] = np.nan
df["period"] = np.where(df["review_datetime"] >= POLICY, "after_paid_checkin", "before_paid_checkin")
print(df.shape)""")
md("### Outliers\nScore is bounded 1–5. `thumbs_up`, `text_len` and `reply_hours` are skewed: real values, kept.")
code("""print(df[["thumbs_up", "text_len", "reply_hours"]].describe(percentiles=[.5, .9, .99]).round(1))
q = df["reply_hours"].quantile(.99)
log.append(("reply_hours above 99th pct (kept)", int((df["reply_hours"] > q).sum()), f"> {q:.0f} h"))""")
code("""COLS = ["review_id", "lang", "country", "review_date", "year", "period", "score", "is_negative", "thumbs_up",
        "app_version", "app_major", "text_len", "topic_checkin", "topic_app_bug", "topic_fee", "topic_delay",
        "has_reply", "reply_hours"]
clean = df[COLS].copy()
assert not clean["review_id"].duplicated().any()
clean.to_csv("data_clean.csv", index=False)
pd.DataFrame(log, columns=["step", "rows", "reason"]).to_csv("cleaning_log.csv", index=False)
print(clean.shape); pd.DataFrame(log, columns=["step", "rows", "reason"])""")
md("## 3. Checking the topic rule\n30 random check-in reviews, read by hand.")
code("""smp = df[df["topic_checkin"] == 1].sample(30, random_state=7)
for i, t in enumerate(smp["content"]):
    m = re.search(CHECKIN, t.lower()); print(i, "|", t[max(0, m.start()-60):m.end()+70].replace("\\n", " "))""")
md("""Manual reading: 22 of 30 (73%) are about flight check-in or the boarding pass. The 8 false hits are mostly
**account** registration (sign-up, password, profile). The pre-registered rule is kept for the tests; a stricter rule is checked in section 6.""")
md("## 4. Pre-registered tests")
code("""res = []
w = df
t1 = pd.crosstab(w["topic_checkin"], w["is_negative"]); chi, p, _, _ = stats.chi2_contingency(t1)
s = w.groupby("topic_checkin")["is_negative"].mean()
res.append(["H0-1", "share 1-2 stars: check-in = other", "chi-square", round(chi, 2), p,
            f"check-in {s[1]:.1%} vs other {s[0]:.1%} negative (n={int(w.topic_checkin.sum())} vs {int((w.topic_checkin==0).sum())})"])
t2 = pd.crosstab(w["period"], w["topic_checkin"]); chi2_, p2, _, _ = stats.chi2_contingency(t2)
s2 = w.groupby("period")["topic_checkin"].mean(); n2 = w["period"].value_counts()
res.append(["H0-2", "share of check-in reviews: before = after 2023-08-03", "chi-square", round(chi2_, 2), p2,
            f"before {s2['before_paid_checkin']:.1%} of {n2['before_paid_checkin']} vs after {s2['after_paid_checkin']:.1%} of {n2['after_paid_checkin']}"])
t3 = pd.crosstab(w["topic_checkin"], w["has_reply"]); chi3, p3, _, _ = stats.chi2_contingency(t3)
s3 = w.groupby("topic_checkin")["has_reply"].mean()
res.append(["H0-3", "share with company reply: check-in = other", "chi-square", round(chi3, 2), p3,
            f"check-in {s3[1]:.1%} vs other {s3[0]:.1%} answered"])
out = pd.DataFrame(res, columns=["hypothesis", "H0", "test", "statistic", "p_value", "effect"])
out["decision"] = np.where(out["p_value"] < ALPHA, "H0 rejected", "H0 not rejected")
out.to_csv("test_results.csv", index=False); out""")
md("## 5. Figure")
code("""y = df.groupby("year").agg(share=("topic_checkin", "mean"), n=("score", "size"))
neg_ = df.groupby("topic_checkin")["is_negative"].mean() * 100
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].bar(y.index.astype(str), y["share"] * 100, color="#4a7ab0"); ax[0].set_title("Share of reviews about check-in, % (by year)")
for i, (sh, n) in enumerate(zip(y["share"], y["n"])): ax[0].text(i, sh * 100 + .3, f"n={n}", ha="center", fontsize=7)
ax[0].axvline(2.5, color="#d9822b", ls="--"); ax[0].text(2.55, ax[0].get_ylim()[1] * .92, "paid airport\\ncheck-in\\n(Aug 2023)", fontsize=7, color="#d9822b")
ax[1].bar(["other reviews", "check-in reviews"], [neg_[0], neg_[1]], color=["#9aa7b4", "#d9822b"]); ax[1].set_title("Share of 1-2 star reviews, %")
for i, v in enumerate([neg_[0], neg_[1]]): ax[1].text(i, v + 1, f"{v:.0f}%", ha="center")
plt.tight_layout(); plt.savefig("checkin_reviews.png", dpi=150)""")
md("## 6. Exploratory (not pre-registered)")
code("""print(df.groupby(["topic_checkin", "topic_app_bug"]).agg(n=("score", "size"), neg=("is_negative", "mean")).round(3))
print(df.groupby(["topic_checkin", "topic_fee"]).agg(n=("score", "size"), neg=("is_negative", "mean")).round(3))
print("delay reviews:", int(df.topic_delay.sum()), "negative share", round(df[df.topic_delay == 1].is_negative.mean(), 3))
print(df.groupby("year")[["topic_checkin", "is_negative", "has_reply"]].mean().round(3))""")
md("### Robustness: stricter rule (drops account sign-up words)")
code("""ACCOUNT = r"пароль|парол|аккаунт|профил|логин|войти|вход|почт|e-mail|email"
strict = ((df["topic_checkin"] == 1) & ~low.str.contains(ACCOUNT)).astype(int)
print("strict check-in reviews:", int(strict.sum()))
for name, a, b in [("H0-1 negative share", strict, df["is_negative"]), ("H0-2 period", df["period"], strict)]:
    chi, p, _, _ = stats.chi2_contingency(pd.crosstab(a, b)); print(name, "p =", f"{p:.2g}")
print(df.assign(strict=strict).groupby("strict")["is_negative"].mean().round(3))
print(df.assign(strict=strict).groupby("period")["strict"].mean().round(3))""")
md("## 7. Bias check\n- Reviewers are self-selected (angry and very happy users write more); results describe reviewers, not all passengers.\n- Only Android users; Google may hide spam reviews.\n- Most reviews are from 2020–2023; only ~210 are from 2025–2026, so the recent picture is based on few reviews.\n- The topic rule is keyword-based; precision checked by hand on 30 reviews.\n- The app is used to buy tickets too, so many reviews are about the app in general, not about flights.\n- `period` compares two time ranges: other changes (app versions, COVID recovery in 2020–21) also happened between them.")
nb = nbf.v4.new_notebook(); nb["cells"] = C
ExecutePreprocessor(timeout=600, kernel_name="python3").preprocess(nb, {"metadata": {"path": "."}})
nbf.write(nb, "analysis.ipynb"); print("analysis.ipynb written and executed")
