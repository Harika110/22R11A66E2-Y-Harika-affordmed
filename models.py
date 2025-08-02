from pydantic import BaseModel, HttpUrl

# Request body for creating a short URL
class CreateShortURL(BaseModel):
    original_url: HttpUrl
    validity_minutes: int = 30
    custom_code: str | None = None

# Response body for returning a created short URL
class ShortURLInfo(BaseModel):
    short_url: str
    expiry: str
