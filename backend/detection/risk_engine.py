def calculate_risk(event):
    """
    Calculate risk score based on file activity event type.
    """

    RISK_MAP = {
        "RENAME": 70,
        "MODIFY": 30,
        "DELETE": 60,
        "CREATE": 10,
        "ENCRYPT": 90,   # future extension
    }

    return RISK_MAP.get(event, 10)

