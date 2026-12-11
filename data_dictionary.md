# data_clean.csv — data dictionary

| Column | Type | Meaning |
|---|---|---|
| review_id | text | Google Play review id (unique) |
| lang | text | language requested from Google Play (ru / kk / en) |
| country | text | store country requested (kz / ru / us) |
| review_date | date | date of the review (last edit) |
| year | int | year of review_date |
| period | text | before_paid_checkin / after_paid_checkin (split at 2023-08-03) |
| score | int 1–5 | star rating |
| is_negative | 0/1 | target: 1 if score ≤ 2 |
| thumbs_up | int | "helpful" votes |
| app_version | text | app version, 'unknown' if missing |
| app_major | text | first number of app_version |
| text_len | int | length of the review text, characters |
| topic_checkin | 0/1 | text matches `регистрац|check-in|check in|checkin|посадочн|boarding pass|тіркел` (pre-registered) |
| topic_app_bug | 0/1 | exploratory: error / crash / not working words |
| topic_fee | 0/1 | exploratory: fee / extra payment / fine words |
| topic_delay | 0/1 | exploratory: delay / cancel words |
| has_reply | 0/1 | the company replied |
| reply_hours | float | hours from review to reply; empty if no reply or reply before the edited review |
