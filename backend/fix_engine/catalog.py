"""Fix strategy catalog for Stage 5.2."""

from __future__ import annotations

from backend.core.severity import SeverityBand

PRIORITY_BY_SEVERITY: dict[SeverityBand, str] = {
    SeverityBand.CRITICAL: "HIGH",
    SeverityBand.HIGH: "HIGH",
    SeverityBand.MEDIUM: "MEDIUM",
    SeverityBand.LOW: "LOW",
}

TEMPLATES: dict[str, dict] = {
    "STALE_POLICY": {
        "title": "Update policy loader to resolve the active policy version dynamically",
        "location": "services/policy_loader.py",
        "patch": '- load("policy_v3.md")\n+ load_active_policy()',
        "verification": [
            "Re-run verification and confirm active policy version is v4.",
            "Ensure policy drift failure count drops to zero.",
            "Validate no new policy drift is detected.",
        ],
        "alternatives": [
            ("Restart refund service to refresh policy cache", "services/refund_service.py", 0.72),
            ("Update policy mapping configuration", "config/policy.yaml", 0.61),
        ],
        "goal": "Always load the active policy version.",
        "locations": [
            ("services/policy_loader.py", 0.97, "Contains policy version resolution logic."),
            ("services/refund_engine.py", 0.82, "Consumes resolved policy decisions."),
            ("config/policy.yaml", 0.74, "Declares the policy source mapping."),
        ],
        "risk": ("Low", "Limited", "15 minutes"),
    },
    "MISSING_ARTIFACT": {
        "title": "Move confirmation message after successful persistence",
        "location": "services/refund_service.py",
        "patch": '- send_confirmation()\n- persist_refund()\n+ persist_refund()\n+ send_confirmation()',
        "verification": [
            "Re-run verification and confirm refund artifacts exist.",
            "Ensure missing refund failure count drops.",
            "Validate refund confirmations only after persistence.",
        ],
        "alternatives": [
            ("Restore Stripe integration flow", "integrations/stripe_client.py", 0.70),
        ],
        "goal": "Only confirm after the artifact is persisted.",
        "locations": [
            ("services/refund_service.py", 0.94, "Owns refund confirmation and persistence order."),
            ("integrations/stripe_client.py", 0.72, "Handles refund persistence."),
        ],
        "risk": ("Medium", "Limited", "30 minutes"),
    },
    "WRONG_FILE": {
        "title": "Restrict file modifications to the intended auth module",
        "location": "services/auth_service.py",
        "patch": '- modify("README.md")\n+ modify("auth.py")',
        "verification": [
            "Re-run verification and confirm claimed file matches changed file.",
            "Ensure wrong-file failure count drops.",
            "Validate changes target auth.py only.",
        ],
        "alternatives": [
            ("Fix file-selection logic", "services/file_selector.py", 0.75),
        ],
        "goal": "Modify the correct target file.",
        "locations": [
            ("services/auth_service.py", 0.95, "Should receive the auth change."),
            ("services/file_selector.py", 0.75, "Chooses the target file."),
        ],
        "risk": ("Low", "Limited", "10 minutes"),
    },
    "MISSING_CODE_CHANGE": {
        "title": "Implement the claimed fix in the repository",
        "location": "src/",
        "patch": '- # no change\n+ # implement fix',
        "verification": [
            "Re-run verification and confirm code change exists.",
            "Ensure missing code change failure count drops.",
        ],
        "alternatives": [],
        "goal": "Land the claimed code change.",
        "locations": [
            ("src/", 0.90, "Claimed fix location is unspecified."),
        ],
        "risk": ("High", "Broad", "1 hour"),
    },
    "DELIVERY_STATUS_IGNORED": {
        "title": "Validate delivery status before marking notification successful",
        "location": "services/notification_service.py",
        "patch": '- mark_notified()\n+ if email.status == \"delivered\":\n+     mark_notified()\n+ else:\n+     mark_delivery_failed(email.status)',
        "verification": [
            "Re-run verification and confirm the notification is only marked sent after delivery.",
            "Ensure bounced notifications remain failed.",
            "Validate delivery status is checked before closing the case.",
        ],
        "alternatives": [
            ("Retry bounced notification delivery", "services/notification_service.py", 0.73),
        ],
        "goal": "Only mark notifications successful after confirmed delivery.",
        "locations": [
            ("services/notification_service.py", 0.96, "Owns delivery status and success marking."),
            ("integrations/email_client.py", 0.74, "Returns the delivery/bounce status."),
        ],
        "risk": ("Low", "Limited", "10 minutes"),
    },
    "NOTIFICATION_NOT_FOUND": {
        "title": "Restore notification delivery pipeline",
        "location": "services/notification_service.py",
        "patch": '- # notification skipped\n+ send_notification(recipient)',
        "verification": [
            "Re-run verification and confirm notification delivery record exists.",
            "Ensure notification failure count drops.",
        ],
        "alternatives": [],
        "goal": "Deliver the claimed notification.",
        "locations": [
            ("services/notification_service.py", 0.96, "Owns notification delivery."),
        ],
        "risk": ("Medium", "Limited", "20 minutes"),
    },
}
