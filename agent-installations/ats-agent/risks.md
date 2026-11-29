# ATS Agent — Risks

| Risk | Severity | Mitigation / current treatment |
|---|---|---|
| ATS capability is unfinished and does not provide analysis | High product | Package status `disabled`; registry status `INACTIVE`; direct calls fail closed with `ATS_DISABLED`. |
| Historical handoffs and deployment reports describe a former live integration | High operational | Treat those reports as historical evidence only; they do not authorize current execution or imply the current source has an outbound client. |
| A future reimplementation could expose job/profile data externally | High privacy/security | No recipient or transport is configured. Require a separately reviewed design, privacy approval, and explicit authorization before any re-enable. |
| Shared dispatch infrastructure also serves other capabilities | Medium operational | Keep shared Orders/dispatch functionality unchanged; ATS work is rejected by eligibility. |

Stop condition: any ATS work reaches execution or emits an ATS `ORDER_RESULT` while the package remains disabled. Investigate without enabling or redriving ATS work.
