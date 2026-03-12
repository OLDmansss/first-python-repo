from datetime import datetime
from random import randint


def generate_ticket_no() -> str:
    return f"TK{datetime.now().strftime('%Y%m%d%H%M%S')}{randint(100, 999)}"
