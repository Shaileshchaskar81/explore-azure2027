# Material cut from Part 1, for Part 2

Facts checked against the repo on 2026-12-12. Re-check before use.

## Designing for a single approver

One decision I had to make early was how the platform will approve its own fixes, even though no fix will run until phase 4. The trap with a team of one is that the "approval" becomes me clicking yes to my own request.

The model I accepted (ADR 0012) has two tiers. A restart, or a small scale change on one resource in dev or test, needs one approval. A rollback, anything in production, or anything touching more than one resource also needs a five-minute wait with a cancel button. Every approval covers one exact proposal, expires after 30 minutes and works once. The remediation service checks all of that itself rather than trusting the agent's word, and if the approval system is unavailable, nothing runs.

## The second application

The first sample application is two small Python services on Azure Container Apps, one calling the other, sending traces and logs to Application Insights. The platform needs something real to investigate, and later stories will inject faults into it.

The first deploy added four resources and then found two problems that no document would have predicted:

- **Azure adds a default setting that Terraform didn't know about.** The repeat-plan check wanted to remove it, so Terraform never settled at "no changes".
- **The first request after idle failed.** The back-end service had scaled to zero and takes about 30 seconds to wake up, but the front-end waited only five. I raised the wait to 45 seconds. Once warm, the same request returned in about 0.14 seconds.

The fixes are merged (PR 51). The first problem was caught by the repeat-plan check built into the pipeline two days earlier, in story 1.3.

Story 1.4 is closed (2026-12-13): second deploy passed the repeat-plan check; destroy removed 11 resources and rebuild added 11 with no drift; one trace spans both services; both apps scale to 0. Note the first request after idle took 49 seconds when both services woke, not 30.
