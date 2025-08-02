from datetime import datetime, timedelta
import string, random

# In-memory database to store short URLs
# Structure: {code: {"url": str, "expiry": datetime, "clicks": []}}
short_url_db = {}

def create_shortcode(length: int = 6) -> str:
    """Generate a random shortcode using lowercase letters and digits."""
    chars = string.ascii_lowercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def save_short_url(code: str, original_url: str, validity_minutes: int):
    """Save a short URL entry with expiry in the in-memory DB."""
    expiry_time = datetime.utcnow() + timedelta(minutes=validity_minutes)
    short_url_db[code] = {
        "url": original_url,
        "expiry": expiry_time,
        "clicks": [],
        "created_at": datetime.utcnow()
    }
    return expiry_time

def get_short_url(code: str):
    """Retrieve a short URL entry if it exists and is not expired."""
    record = short_url_db.get(code)
    if record and datetime.utcnow() < record["expiry"]:
        return record
    return None

def is_code_used(code: str) -> bool:
    """Check if a shortcode is already taken."""
    return code in short_url_db
