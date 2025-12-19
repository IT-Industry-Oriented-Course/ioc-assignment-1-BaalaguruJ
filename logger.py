import json
from datetime import datetime
import os

os.makedirs("logs", exist_ok=True)

def log_action(action_type, data):
    """
    Logs actions for audit.
    """
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "action": action_type,
        "data": data
    }
    with open("logs/audit.log", "a") as f:
        f.write(json.dumps(log_entry) + "\n")
