# Security and configuration policy
## Secret handling
Store API keys, database passwords and access tokens in the deployment platform's secret manager or environment variables. Never put secrets in Git, screenshots, chat messages or client-side JavaScript.
## Leaked credentials
When a credential is accidentally committed to Git, revoke and rotate it immediately, notify the security lead, and review access logs. Removing the file from the latest commit is not sufficient.
## Access and retention
Give production access only to approved staff with least-privilege permissions and multi-factor authentication. Sanitized application logs are retained for 30 days; avoid recording personal data or full request bodies.
## Database backups
Production databases are backed up daily. Test restore procedures once per month. Backups must be encrypted and accessible only to authorized operators.
