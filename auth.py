"""Demo logins. The app checks passwords; SpiceDB never sees them."""
import hmac

USERS = {  # username: (display name, demo password)
    "priya": ("Priya", "priya-demo-1"),
    "tom": ("Tom", "tom-demo-2"),
    "marcus": ("Marcus", "marcus-demo-3"),
    "dr_okafor": ("Dr Okafor", "okafor-demo-4"),
}


def login(username, password):
    record = USERS.get(username)
    return bool(record) and hmac.compare_digest(record[1], password)
