import json
from datetime import datetime, timedelta
from pathlib import Path

# -----------------------------
# In-Memory Database
# -----------------------------
# Structure: {code: {"url": str, "expiry": datetime, "clicks": [], "created_at": datetime}}
short_url_db = {}

# File for persistence (optional)
DB_FILE = Path("short_urls.json")


def save_to_file():
    """Persist current DB to JSON file."""
    # Convert datetime objects to strings
    serializable_db = {
        code: {
            "url": data["url"],
            "expiry": data["expiry"].isoformat(),
            "created_at": data["created_at"].isoformat(),
            "clicks": data["clicks"]
        }
        for code, data in short_url_db.items()
    }
    with open(DB_FILE, "w") as f:
        json.dump(serializable_db, f, indent=4)


def load_from_file():
    """Load DB from JSON file if it exists."""
    if DB_FILE.exists():
        with open(DB_FILE, "r") as f:
            raw_data = json.load(f)
            for code, data in raw_data.items():
                short_url_db[code] = {
                    "url": data["url"],
                    "expiry": datetime.fromisoformat(data["expiry"]),
                    "created_at": datetime.fromisoformat(data["created_at"]),
                    "clicks": data["clicks"]
                }


def save_short_url(code: str, original_url: str, validity_minutes: int):
    """Store a short URL in DB with an expiry time."""
    expiry_time = datetime.utcnow() + timedelta(minutes=validity_minutes)
    short_url_db[code] = {
        "url": original_url,
        "expiry": expiry_time,
        "created_at": datetime.utcnow(),
        "clicks": []
    }
    save_to_file()  # Persist change
    return expiry_time


def get_short_url(code: str):
    """Retrieve a short URL if it exists and is not expired."""
    record = short_url_db.get(code)
    if record and datetime.utcnow() < record["expiry"]:
        return record
    return None


def is_code_taken(code: str) -> bool:
    """Check if a shortcode is already used."""
    return code in short_url_db


def log_click(code: str, client_ip: str):
    """Add a click log to a short URL entry."""
    record = short_url_db.get(code)
    if record:
        record["clicks"].append({
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "client_ip": client_ip
        })
        save_to_file()  # Persist after logging click
