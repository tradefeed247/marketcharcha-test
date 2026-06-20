from fastapi import APIRouter
from app.config import supabase
from app.models import StockResponse, SectorResponse
from typing import List

router = APIRouter(prefix="/stocks", tags=["stocks"])

@router.get("/", response_model=List[StockResponse])
async def list_stocks():
    """Return all stocks (for dropdowns, search, etc.)"""
    res = supabase.table("stocks").select("id, symbol, name, exchange").execute()
    return res.data or []

@router.get("/sectors", response_model=List[SectorResponse])
async def list_sectors():
    """Return all sectors"""
    res = supabase.table("sectors").select("id, name").execute()
    return res.data or []
