from datetime import date


def get_latest_leave_date(today: date | None = None) -> date:
    """
    Laatste dag waarop verlof nog aangevraagd mag worden:
    31 december van volgend jaar.
    """
    today = today or date.today()

    return date(today.year + 1, 12, 31)