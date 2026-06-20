from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Request / Response models

class StockResponse(BaseModel):
    id: str
    symbol: str
    name: str
    exchange: Optional[str] = "NSE"

class SectorResponse(BaseModel):
    id: str
    name: str

class DebateResponse(BaseModel):
    id: str
    headline: str
    content: Optional[str] = ""
    stance: str
    associated_type: Optional[str] = None
    stock_symbol: Optional[str] = None
    sector_name: Optional[str] = None
    username: str
    created_at: datetime
    likes: int = 0
    comments_count: int = 0

class DebateCreateRequest(BaseModel):
    headline: str
    content: Optional[str] = ""
    stance: str  # "bullish" | "bearish" | "not_sure"
    stock_symbol: Optional[str] = None
    sector_name: Optional[str] = None

class ProfileResponse(BaseModel):
    id: str
    username: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    investing_style: Optional[str] = None
    is_sebi_registered: bool = False
    avatar_url: Optional[str] = None
