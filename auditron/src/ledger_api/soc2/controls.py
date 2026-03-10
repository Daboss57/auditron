"""SOC 2 Trust Service Criteria definitions and action-type mapping."""

import fnmatch
from typing import Any

# SOC 2 Trust Service Criteria relevant to AI agent operations
CONTROLS: dict[str, dict[str, Any]] = {
    "CC6.1": {
        "id": "CC6.1",
        "name": "Logical Access Security",
        "category": "Logical and Physical Access Controls",
        "description": (
            "The entity implements logical access security software, infrastructure, "
            "and architectures over protected information assets to protect them from "
            "security events."
        ),
        "patterns": ["auth.*", "access.*", "permission.*", "api_key.*", "token.*"],
    },
    "CC6.2": {
        "id": "CC6.2",
        "name": "User Registration and Authorization",
        "category": "Logical and Physical Access Controls",
        "description": (
            "Prior to issuing system credentials and granting system access, the entity "
            "registers and authorizes new internal and external users."
        ),
        "patterns": ["user.create", "user.invite", "auth.register", "auth.mfa_*"],
    },
    "CC6.3": {
        "id": "CC6.3",
        "name": "Access Removal",
        "category": "Logical and Physical Access Controls",
        "description": (
            "The entity removes access to protected information assets when appropriate."
        ),
        "patterns": [
            "user.deactivate",
            "user.delete",
            "permission.revoke",
            "api_key.revoke",
            "token.revoke",
        ],
    },
    "CC7.1": {
        "id": "CC7.1",
        "name": "Infrastructure and Software Monitoring",
        "category": "System Operations",
        "description": (
            "To meet its objectives, the entity uses detection and monitoring procedures "
            "to identify changes to configurations that result in the introduction of "
            "new vulnerabilities and susceptibilities to newly discovered vulnerabilities."
        ),
        "patterns": ["monitor.*", "alert.*", "scan.*", "health.*", "audit.*"],
    },
    "CC7.2": {
        "id": "CC7.2",
        "name": "Security Event Detection",
        "category": "System Operations",
        "description": (
            "The entity monitors system components and the operation of those components "
            "for anomalies that are indicative of malicious acts, natural disasters, and "
            "errors affecting the entity's ability to meet its objectives."
        ),
        "patterns": ["anomaly.*", "alert.trigger", "threshold.*", "violation.*"],
    },
    "CC7.3": {
        "id": "CC7.3",
        "name": "Security Incident Evaluation",
        "category": "System Operations",
        "description": (
            "The entity evaluates security events to determine whether they could or "
            "have resulted in a failure of the entity to meet its objectives and, if so, "
            "takes actions to prevent or address such failures."
        ),
        "patterns": ["incident.*", "escalation.*", "rollback.*", "recovery.*"],
    },
    "CC7.4": {
        "id": "CC7.4",
        "name": "Security Incident Response",
        "category": "System Operations",
        "description": (
            "The entity responds to identified security incidents by executing a defined "
            "incident response program to understand, contain, remediate, and communicate "
            "security incidents."
        ),
        "patterns": [
            "incident.respond",
            "incident.resolve",
            "notification.*",
            "remediation.*",
        ],
    },
    "CC8.1": {
        "id": "CC8.1",
        "name": "Infrastructure and Software Changes",
        "category": "Change Management",
        "description": (
            "The entity authorizes, designs, develops or acquires, configures, documents, "
            "tests, approves, and implements changes to infrastructure, data, software, "
            "and procedures to meet its objectives."
        ),
        "patterns": [
            "deploy.*",
            "config.*",
            "migration.*",
            "release.*",
            "update.*",
            "change.*",
        ],
    },
}

# Every logged action is evidence for general monitoring
UNIVERSAL_CONTROL_IDS = ["CC7.1"]


def match_action_type(action_type: str) -> list[dict[str, Any]]:
    """Return all SOC 2 controls whose patterns match the given action type."""
    matched: list[dict[str, Any]] = []
    for control in CONTROLS.values():
        for pattern in control["patterns"]:
            if fnmatch.fnmatch(action_type, pattern):
                matched.append(control)
                break
    return matched
