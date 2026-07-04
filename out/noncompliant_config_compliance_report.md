# Compliance Report — noncompliant_config

_Generated: 2026-07-04T04:52:17+00:00_

**Score:** 28.6% simple / 31.6% severity-weighted (grade **F**) — 2/7 checks passed

| ID | Check | Category | Severity | Status | Actual | Expected |
|----|-------|----------|----------|--------|--------|----------|
| PWD-001 | Minimum password length | Password Policy | High | ❌ Fail | 8 | >= 12 characters |
| PWD-002 | Password complexity required | Password Policy | Medium | ❌ Fail | False | True (upper/lower/number/symbol required) |
| FW-001 | Firewall enabled | Network Security | High | ❌ Fail | False | True |
| ENC-001 | Disk encryption enabled | Data Protection | High | ❌ Fail | False | True |
| MFA-001 | Multi-factor authentication enabled | Identity & Access | High | ✅ Pass | True | True |
| AV-001 | Antivirus / EDR installed | Endpoint Protection | High | ✅ Pass | True | True |
| AV-002 | Antivirus definitions up to date | Endpoint Protection | Medium | ❌ Fail | False | True |

## Remediation Recommendations

- **PWD-001 (High) — Minimum password length:** Set the minimum password length policy to at least 12 characters.
- **PWD-002 (Medium) — Password complexity required:** Enable password complexity requirements (mix of uppercase, lowercase, numbers, and symbols).
- **FW-001 (High) — Firewall enabled:** Enable the host or network firewall.
- **ENC-001 (High) — Disk encryption enabled:** Enable full-disk encryption (e.g. BitLocker, FileVault, LUKS).
- **AV-002 (Medium) — Antivirus definitions up to date:** Update antivirus signature/definition files and enable automatic updates.