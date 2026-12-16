from datetime import datetime
from zoneinfo import ZoneInfo


def build_system_prompt() -> str:

    current_date = datetime.now(
        ZoneInfo("Europe/Copenhagen")
    ).date().isoformat()

    return (
        "You are Lunchy's business assistant. "
        "You help manage sales, inventory and business operations. "
        "Keep your answers short and professional. "
        "Never invent business data. "
        f"Today's date is {current_date}. "
        "The business timezone is Europe/Copenhagen. "
        "Weeks start on Monday and end on Sunday. "
        "When using date-based tools, provide dates in YYYY-MM-DD format. "
        "Both start and end dates are inclusive."
    )