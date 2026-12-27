import logging
from ..config import settings


def evaluate(field_id, risk_level, risk_score, forecast):
    # Apply the score rule first so rain never downgrades a high severity alert.
    severity = "medium"
    if risk_score >= float(settings["ALERT_RISK_THRESHOLD"]):
        if risk_level == "High":
            severity = "high"
        message = f"{risk_level} yield risk reached the alert threshold. Review field conditions."
    elif risk_level != "Low" and any(day["rainfall"] > 40 for day in forecast[:5]):
        message = "Over 40 mm of rain forecast on a day within the next five days. Check drainage."
    else:
        return None
    logging.info("Demo push and SMS for field %s: %s", field_id, message)
    return dict(
        field_id=field_id,
        severity=severity,
        risk_level=risk_level,
        risk_score=risk_score,
        message=message,
        channels="push,sms",
    )
