# Release policy
## Standard release windows
Standard production releases take place Tuesday or Thursday, from 10:00 to 14:00 PKT. Emergency hotfixes can be scheduled outside these windows with incident commander approval.
## Production approvals
Before deploying to production, the release owner must obtain one QA approval and one engineering lead approval. Staging deployment requires passing automated checks but no production approval.
## Pre-release checklist
Before a production release, confirm passing unit and integration tests, a recent backup, a verified rollback plan, and a named release owner. Run a smoke test immediately after deployment.
## Rollback conditions
Roll back if the HTTP 5xx error rate exceeds 2% for five consecutive minutes or a critical customer workflow fails. The release owner informs the incident commander and records the rollback in the release ticket.
