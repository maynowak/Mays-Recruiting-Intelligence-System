# ATS Agent — Handoff (historical context; current source is disabled)

- **Agent:** `ats-agent`, capability `analyze.job`, runtime version 1.0.0.
- **Source:** mays-ris `f0c707c6e80638a6489194b3be98374718a6a522`; Orders pin `016cdfd6ac62565dcec9a2fee78cb898fb919e59`.
- **Historical live status (ris-dev2, 2026-11-18):** the former implementation was reported deployed and live-E2E PASS with synthetic data. This is not current activation evidence; the current source is intentionally disabled and has no ATS HTTP transport.
- **Observed evidence:** work `COMPLETED` + `orderResultDelivery=SENT`; Orders `processing=COMPLETED`, `bodyVersion=2.0`, score 67, order status `PENDING`; owner 200 / foreign 404 / invalid token 401; duplicate no second write; retail 201/200; queues/DLQs 0.
- **Test data:** synthetic users/entitlement deleted; profiles revoked; two test orders and work rows remain as evidence only.
- **Not enabled:** partner traffic; production `ris-dev`.
- **Current status:** package `disabled`, registry `INACTIVE`; no ATS execution, outbound calls, or ATS result delivery. Re-enable only under a separately authorized design and review.
- **Do not:** point at Orders `main` without reworking the result consumer contract; seed secrets via Terraform; print or store the HMAC value.
