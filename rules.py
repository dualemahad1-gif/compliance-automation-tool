"""
rules.py
--------
Defines the compliance rules (checks) used by the tool, and the logic
to evaluate a given system configuration dict against them.

Each Rule knows:
  - how to pull the relevant value(s) out of the config
  - what "pass" looks like
  - how severe a failure is
  - what to tell the user to do about it

To add a new check, just append a new Rule() to the RULES list below.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Optional


def get_nested(config: dict, dotted_path: str, default: Any = None) -> Any:
    """Fetch config['a']['b']['c'] using the string 'a.b.c'. Missing keys -> default."""
    node = config
    for part in dotted_path.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return default
    return node


@dataclass
class Rule:
    id: str
    name: str
    category: str
    severity: str  # "High", "Medium", "Low"
    path: str  # dotted path into the config, used to fetch the actual value
    expected_description: str
    remediation: str
    # check(actual_value, full_config) -> bool
    check: Callable[[Any, dict], bool]
    # optional custom formatter for showing the "actual" value in the report
    format_actual: Optional[Callable[[Any], str]] = None


@dataclass
class RuleResult:
    rule: Rule
    passed: bool
    actual_value: Any

    @property
    def actual_display(self) -> str:
        if self.rule.format_actual:
            return self.rule.format_actual(self.actual_value)
        if self.actual_value is None:
            return "not specified"
        return str(self.actual_value)


# ---------------------------------------------------------------------------
# Rule definitions
# ---------------------------------------------------------------------------

MIN_PASSWORD_LENGTH = 12

RULES = [
    Rule(
        id="PWD-001",
        name="Minimum password length",
        category="Password Policy",
        severity="High",
        path="password_policy.min_length",
        expected_description=f">= {MIN_PASSWORD_LENGTH} characters",
        remediation=(
            f"Set the minimum password length policy to at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        ),
        check=lambda v, cfg: isinstance(v, (int, float)) and v >= MIN_PASSWORD_LENGTH,
    ),
    Rule(
        id="PWD-002",
        name="Password complexity required",
        category="Password Policy",
        severity="Medium",
        path="password_policy.require_complexity",
        expected_description="True (upper/lower/number/symbol required)",
        remediation=(
            "Enable password complexity requirements (mix of uppercase, "
            "lowercase, numbers, and symbols)."
        ),
        check=lambda v, cfg: v is True,
    ),
    Rule(
        id="FW-001",
        name="Firewall enabled",
        category="Network Security",
        severity="High",
        path="firewall.enabled",
        expected_description="True",
        remediation="Enable the host or network firewall.",
        check=lambda v, cfg: v is True,
    ),
    Rule(
        id="ENC-001",
        name="Disk encryption enabled",
        category="Data Protection",
        severity="High",
        path="disk_encryption.enabled",
        expected_description="True",
        remediation=(
            "Enable full-disk encryption (e.g. BitLocker, FileVault, LUKS)."
        ),
        check=lambda v, cfg: v is True,
    ),
    Rule(
        id="MFA-001",
        name="Multi-factor authentication enabled",
        category="Identity & Access",
        severity="High",
        path="mfa.enabled",
        expected_description="True",
        remediation=(
            "Require MFA for all user logins, especially privileged accounts."
        ),
        check=lambda v, cfg: v is True,
    ),
    Rule(
        id="AV-001",
        name="Antivirus / EDR installed",
        category="Endpoint Protection",
        severity="High",
        path="antivirus.installed",
        expected_description="True",
        remediation="Install and enable an antivirus or EDR agent.",
        check=lambda v, cfg: v is True,
    ),
    Rule(
        id="AV-002",
        name="Antivirus definitions up to date",
        category="Endpoint Protection",
        severity="Medium",
        path="antivirus.up_to_date",
        expected_description="True",
        remediation=(
            "Update antivirus signature/definition files and enable "
            "automatic updates."
        ),
        check=lambda v, cfg: v is True,
    ),
]


def evaluate_config(config: dict) -> list[RuleResult]:
    """Run every rule in RULES against the given config dict."""
    results = []
    for rule in RULES:
        actual = get_nested(config, rule.path, default=None)
        passed = False
        try:
            passed = bool(rule.check(actual, config))
        except Exception:
            passed = False
        results.append(RuleResult(rule=rule, passed=passed, actual_value=actual))
    return results
