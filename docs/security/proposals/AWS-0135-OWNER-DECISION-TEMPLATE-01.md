# AWS-0135 Owner Decision Template

**Status:** PROPOSED / UNAPPROVED — decision requested; no risk acceptance recorded.
**Finding status:** Both AWS-0135 HIGHs remain OPEN. This memo does not authorize
Terraform changes, AWS operations, a scanner exception, or closure.

## Evidence links

- [SQS Terraform configuration](../../../terraform/modules/sqs/main.tf#L52-L62):
  selects SSE-SQS when `sqs_managed_sse_enabled` is true and the KMS path when
  false.
- [SSE-SQS queue resources](../../../terraform/modules/sqs/main.tf#L91-L119):
  worker queues and DLQ set `sqs_managed_sse_enabled = true`.
- [KMS fallback worker queues](../../../terraform/modules/sqs/main.tf#L121-L137):
  worker queues use `kms_master_key_id = "alias/aws/sqs"` (line 130).
- [KMS fallback DLQ](../../../terraform/modules/sqs/main.tf#L139-L146):
  DLQ uses `kms_master_key_id = "alias/aws/sqs"` (line 144).
- [Module variable default](../../../terraform/modules/sqs/variables.tf#L28-L32):
  `sqs_managed_sse_enabled` defaults to false.
- [Security triage decision matrix](../RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md#L101-L121):
  CMK rows are conditional on individual risk review and owner approval; no
  blanket CMK mandate is inferred, and no Terraform change is approved there.
- [Finding register](../RIS-PR25-SECURITY-FINDINGS-REGISTER.json#L93-L124):
  fingerprints `937ac5a0b65fdabe31f2-1` (line 130) and
  `937ac5a0b65fdabe31f2-2` (line 144) are OPEN and require owner/policy and
  authorized read-only deployed-encryption evidence before correction.
- [Retained scanner summary](../../reports/evidence-review-01/security-consolidated/summary.md#L34-L35):
  reports both AWS-0135 HIGHs as missing customer-managed-key encryption.

The source demonstrates configured encryption, but does not establish deployed
settings, actual queue use/payloads, or whether an applicable policy mandates a
CMK. A scanner result alone does not establish that mandate.

## Required owner decisions and evidence

Complete one record per queue, including the DLQ. Attach evidence or cite its
controlled location; do not enter message contents, credentials, or personal
data in this record.

### A. Authority and CMK mandate

- Applicable policy, standard, contract, or control identifier and exact clause:
  `[identifier, version, section/link]`
- Does it require a customer-managed KMS key for these SQS queues? `[Yes / No /
  Undetermined]`
- Scope and conditions (data class, environment, queue, exceptions):
  `[answer]`
- Decision maker name, role, organization, and delegated authority for this
  policy interpretation: `[name / role / authority]`
- Security/compliance reviewer and decision date: `[name / role / date]`
- Evidence location and review date: `[reference / date]`

If the decision maker cannot identify an applicable authoritative requirement,
record `Undetermined`; do not infer either a mandate or an exemption.

### B. Queue ownership, use, and payload

For each row provide the accountable service/runtime owner and evidence source:

| Queue | Owner | In use? | Producer / consumer | Payload categories and classification (no sample data) | Evidence reference/date |
|---|---|---|---|---|---|
| `work_queue` | | | | | |
| `dlq` | | | | | |
| `agent_cv_queue` | | | | | |
| `agent_ats_queue` | | | | | |
| `agent_match_queue` | | | | | |

Confirm separately whether the documented “unused” status for `agent_ats_queue`
is still accurate. Identify any CV, identity, or other sensitive data categories,
retention/redrive needs, and who requires access to decrypt messages during
incident response. State evidence provenance and date; source configuration
alone is not evidence of actual use or payload.

### C. Acceptability of current encryption

For each queue (or explicitly justified group), answer:

- Reviewed encryption configuration: `[SSE-SQS / SSE-KMS with alias/aws/sqs /
  other / not verified]`
- Is that configuration acceptable under the cited policy and payload
  classification? `[Yes / No / Undetermined]`
- Rationale and applicable policy/control references: `[answer]`
- If not acceptable, required key-control objective (not an implementation
  instruction): `[answer]`
- Operational dependencies to assess before any proposal (producer/consumer
  permissions, redrive, incident decrypt access): `[answer]`
- Queue owner name/role/date: `[name / role / date]`
- Security/compliance authority name/role/date: `[name / role / date]`
- Deployment approver, if a later change is considered: `[name / role / date]`

“Yes, current SSE is acceptable” records a technical/policy determination only;
it is **not** risk acceptance or finding closure. Any risk acceptance requires a
separate explicit decision by the organization's authorized risk owner, with
scope, residual risk, expiry/review date, and approval evidence recorded. No such
acceptance is made by this template.

## Outcome tracking (leave OPEN until separately authorized disposition)

- CMK mandate determination: `[Undetermined / Required / Not required]`
- Current SSE determination, per queue: `[Pending / Acceptable / Not acceptable]`
- Required follow-up evidence/owner/deadline: `[answer]`
- Any remediation proposal or risk acceptance: `[None / separate record link]`

Until authority and evidence above are completed and reviewed, retain both
fingerprints as **OPEN**. No suppression, rebaseline, code change, plan/apply,
deployment, or risk acceptance is implied.
