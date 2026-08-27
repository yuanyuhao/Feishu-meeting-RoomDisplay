# Security Policy

## Sensitive data

The following files must never be committed or attached to a public issue:

- `.env` and any file containing a Feishu App Secret
- `data/*.db` device databases
- uploaded background images that may contain company information
- packaged server folders or ZIP files created from a live deployment
- device tokens, administrator PINs, access logs, and internal IP inventories

The Android application must never contain the Feishu App Secret or tenant access token. It stores only a revocable per-device token issued by the backend.

## Deployment boundary

The default cleartext HTTP configuration is intended only for a trusted LAN. Internet-facing deployments must use HTTPS behind a maintained reverse proxy, restrict administrative access, and keep the backend and dependencies patched.

## Reporting vulnerabilities

Do not open a public issue containing exploit details or secrets. Before publishing the repository, configure a private security-reporting contact and replace this section with that contact or GitHub Private Vulnerability Reporting instructions.
