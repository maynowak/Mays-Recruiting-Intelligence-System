# RIS PR #25 security findings — owner approval packet (draft)

**Overall 690-ID decision: PENDING — NOT APPROVED.** A separate scoped
612-ID B101 decision is recorded below. This packet does not activate or
rewrite the security baseline or gate.

**Scoped decision update (2026-12-17):** the separate 612-ID B101 subset only
has since been approved as `EXPECTED_TEST_BEHAVIOR`, reference
`RIS-PR25-B101-612-APPROVAL-2026-12-17`, hash
`662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`.
This does not approve the overall 690-ID packet. The remaining 78 packet
findings, including the three excluded B101 findings, remain OPEN and the
overall packet decision remains pending. See
[the B101 approval record](proposals/RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.md).

## Exact batch

- Current security run: `50063119328`, candidate
  `caf7d6c6d0318ae3d2ec812607ed67664c35f4b7`.
- Scope: exactly the 690 baseline-new LOW/WARNING findings (676 LOW, 14
  WARNING); the two HIGH findings are excluded.
- Canonical sorted-ID SHA-256:  
  `0d1e8d32cfd241d506e14d3d4049f1fa3e56288491e7f3640f1f712422eba19c`
- Hash input: finding IDs sorted lexicographically, UTF-8 encoded, one ID per
  line, LF after the final ID.
- Per-ID inventory and evidence: [`RIS-PR25-OWNER-APPROVAL-50063119328.json`](RIS-PR25-OWNER-APPROVAL-50063119328.json).
- Current summary: `%LOCALAPPDATA%/Temp/opencode/ris-pr25-security-run-50063119328/report/summary.json`
  (SHA-256 `B3E43D69D0751122E8C821EB350805A27E27DCA85377BF458DDF25B93B5FA221`).
- Prior summary: `%LOCALAPPDATA%/Temp/opencode/pr25-security-batch03-50013617125/summary.json`
  (SHA-256 `2F079808D97BFD4E4816E4AE3C7BA601336AC725F959670384BC9675D988939C`).
- Baseline: `RIS-SECURITY-FINDINGS-BASELINE-V1.json` (SHA-256
  `4B9589E7B19DAE1A65B1D43A8539FCAD55A67EFACF7225F292C556819102B1FE`).

## Review basis and decision boundary

The current/prior retained summaries provide the finding ID, severity, tool,
rule, path, line, and scanner message for each row, and allow per-ID presence
comparison. The baseline procedure says unreviewed entries default to OPEN;
accepted risk additionally requires an owner, evidence, approval, decision
date, and expiry. The existing baseline approval covers **2,120 different,
previously reviewed IDs** with hash
`86add4f04a47b5d5d769fdcbb40513b77ef925a278c689835a173516f1e02ad4`.
It does not approve this batch.

No disposition is supported by an exact approved-baseline record for any
member of this 690-ID batch. Therefore all 690 entries remain OPEN and no
classification is proposed. Per-ID evidence references and retained
current/prior occurrence details are in the JSON inventory. This is not a
security-gate PASS or a request to suppress, rebaseline, or close findings.

## Explicit owner fields — unfilled

- Decision: `PENDING`
- Owner: `null`
- Decision date: `null`
- Approved batch hash: `null`
- Rationale: `null`
- Approval reference/signature: `null`
- Accepted-risk expiry (if applicable): `null`
