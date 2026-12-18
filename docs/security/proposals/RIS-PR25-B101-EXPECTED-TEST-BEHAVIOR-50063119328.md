# PR #25 B101 evidence review — run 50063119328

**Owner decision recorded: the exact 612-ID subset is approved.** This does not
approve the three excluded findings or any other finding, and does not activate
or alter the historical baseline.

- Scope: exactly the 615 baseline-new LOW Bandit B101 IDs in the existing run
  packet; the other 75 packet findings are excluded.
- Canonical sorted-ID SHA-256 (UTF-8 IDs, lexicographic order, LF after every
  ID): `7bd2dbf4879e3292dd8e4479d1adc955c96e06fc0592754a0a12c433a5a9f556`.
- Machine-readable evidence and per-ID disposition:
  [RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json](RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json)
- Result: 612 IDs have a reported-line assert in a pytest test function under
  `tests/`; 3 helper-function assertions remain OPEN because a direct enclosing
  pytest test could not be established from AST containment. No IDs are
  removed from the evidence inventory.
- Approved set: the 612 supported IDs only, disposition
  `EXPECTED_TEST_BEHAVIOR`, sorted-ID SHA-256
  `662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`
  (UTF-8, LF-delimited, final LF included). The 3 OPEN IDs are excluded from
  this subset hash.
- Precedent: the existing baseline contains approved B101
  `EXPECTED_TEST_BEHAVIOR` entries evidenced as pytest assertions validating
  test contracts. The evidence JSON records the precedent and preserves the
  baseline entry field schema as reference; this proposal itself is not a
  baseline-format approval record.
- A scoped AST scan of Python under `lambda/`, `agents/`, `installer/`, and
  `source/` found 17 `assert` statements, all inside nested copied-project
  `tests/` directories (including installer validation/policy tests). No
  production security or authorization behavior using `assert` as a gate was
  identified. This is a scoped source review, not a whole-repository claim.

The three OPEN IDs are `c880469ea25fd0b1ccd2-1`,
`e759763a2f3f493e65ac-1`, and `ed76f81519dfcb82cac3-1`. Their reported lines
are in helper functions (`variable_block` / `_buildspecs`) rather than within
pytest test function AST ranges. No decision is proposed for them.

## Recorded owner decision

**Decision: APPROVED** — `EXPECTED_TEST_BEHAVIOR` for the exact 612-ID subset
only. The full sorted ID list is recorded under
`owner_approval_request.finding_ids` in the adjacent JSON; its SHA-256 is
`662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102`.

Approval reference: `RIS-PR25-B101-612-APPROVAL-2026-12-17`; decision date:
`2026-12-17`. The approver self-identified as RIS owner; the message did not
provide a natural-person name or cryptographic signature. The explicit
approval message is retained as source evidence in the JSON record.

The three excluded IDs remain OPEN, including pending a fresh exact-head rescan
after their local assertion-to-explicit-error corrections:
`c880469ea25fd0b1ccd2-1`, `e759763a2f3f493e65ac-1`, and
`ed76f81519dfcb82cac3-1`.

The existing baseline remains `PROPOSED_BASELINE_NOT_ACTIVE`; its historical
2,120-ID approval record and hash are unchanged. This scoped decision does not
change the baseline or activate the security gate. The separate 690-ID packet
remains pending for every finding outside this approved subset. No other
finding, blanket B101 exception, HIGH/CRITICAL risk acceptance, suppression,
rebaseline, or release was approved.
