# Pre-registered hypotheses (fixed 2026-12-11, before any test was run)

**Company:** FlyArystan (low-cost airline, Kazakhstan).
**Problem:** passengers complain about extra fees and stress before the flight.
**Bottleneck (own, not in the brief):** online check-in in the FlyArystan app/website. Since 3 Aug 2023 check-in
at the airport is paid (2,000 KZT domestic, $33 international), so when online check-in fails or is unclear,
the passenger pays at the airport or queues. The app is the step where it gets stuck.

**Data:** public Google Play reviews of `kz.flyarystan` (ru, kk, en), collected 2026-12-11; all 1,213 reviews (2020-06 – 2026-12).
**Unit:** one review. **α = 0.05**, two-sided tests.

**Topic rule (fixed before testing):** `topic_checkin = 1` if the text matches
`регистрац|check-in|check in|checkin|посадочн|boarding pass|тіркел` (case-insensitive).
**Target:** `is_negative = 1` if the star rating is 1 or 2.
**Policy date:** 2023-08-03 (airport check-in became paid; NUR.KZ, Sputnik, Astana Times).

| # | H1 | H0 (tested) | Test |
|---|---|---|---|
| H0-1 | Check-in reviews are more often negative than other reviews | Share of 1–2★ is the same for check-in and other reviews | χ² 2×2 |
| H0-2 | After check-in at the airport became paid, check-in became a bigger share of complaints | Share of check-in reviews is the same before and after 2023-08-03 | χ² 2×2 |
| H0-3 | FlyArystan answers check-in complaints less often | Share of reviews with a company reply is the same for check-in and other reviews | χ² 2×2 |

Wording: "H0 rejected / not rejected", never "proved". Anything else is exploratory.
