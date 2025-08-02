from fastapi import FastAPI, HTTPException, Request
from models import CreateShortURL, ShortURLInfo
from middleware import RequestLoggerMiddleware
from database import (
    save_short_url,
    get_short_url,
    is_code_taken,
    log_click,
    load_from_file,
    short_url_db
)
from utils import create_shortcode
from datetime import datetime

# -----------------------------
# Custom Swagger Documentation
# -----------------------------
app = FastAPI(
    title="Mini URL Shortener Service",
    description="""
This is a **mini URL Shortener API** developed as an educational project.  

**Key Features**  
1. Generate short URLs with custom validity.  
2. View statistics like total clicks and expiry time.  
3. Access original URLs using unique short codes.  

Use the interactive API docs to test all endpoints without any external tools.  
""",
    version="1.0.0",
    contact={
        "name": "Assignment Submission",
        "email": "student@example.com"
    },
)

# -----------------------------
# Middleware for Logging
# -----------------------------
app.add_middleware(RequestLoggerMiddleware)

# Load existing data from JSON file if available
load_from_file()

# -----------------------------
# Home Route
# -----------------------------
@app.get("/")
def home():
    """Landing page for root URL."""
    return {
        "message": "Welcome to the URL Shortener API!",
        "usage": {
            "create_short_url": "POST /shorturls",
            "get_short_url_stats": "GET /shorturls/{code}",
            "access_short_url": "GET /{code}"
        },
        "docs": "Visit /docs for interactive API documentation"
    }

# -----------------------------
# Create Short URL
# -----------------------------
@app.post("/shorturls", response_model=ShortURLInfo, status_code=201)
def create_short_link(payload: CreateShortURL, request: Request):
    code = payload.custom_code or create_shortcode()
    while is_code_taken(code):
        code = create_shortcode()

    expiry_time = save_short_url(code, payload.original_url, payload.validity_minutes)

    return ShortURLInfo(
        short_url=f"{request.base_url}{code}",
        expiry=expiry_time.isoformat() + "Z"
    )

# -----------------------------
# Fetch Short URL Statistics
# -----------------------------
@app.get("/shorturls/{code}")
def get_short_url_stats(code: str):
    record = short_url_db.get(code)
    if not record:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return {
        "original_url": record["url"],
        "created_at": record["created_at"].isoformat() + "Z",
        "expiry": record["expiry"].isoformat() + "Z",
        "total_clicks": len(record["clicks"]),
        "click_log": record["clicks"]
    }

# -----------------------------
# Access Short URL (Assignment-style JSON Output)
# -----------------------------
@app.get("/{code}")
def get_short_url_info(code: str, request: Request):
    record = get_short_url(code)
    if not record:
        raise HTTPException(status_code=404, detail="Short URL not found or expired")

    # Track click
    log_click(code, request.client.host)

    return {
        "original_url": record["url"],
        "short_url": f"{request.base_url}{code}",
        "expiry": record["expiry"].isoformat() + "Z",
        "message": "Use this short URL to access the original link."
    }
