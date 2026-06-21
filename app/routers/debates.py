from fastapi import APIRouter, HTTPException, Header
from typing import Optional, List
from datetime import datetime
from app.config import supabase
from app.models import DebateResponse, DebateCreateRequest

router = APIRouter(prefix="/debates", tags=["debates"])

async def get_user_from_token(authorization: Optional[str]) -> dict:
    """Extract user from Supabase JWT (access token)"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.replace("Bearer ", "").strip()
    
    try:
        # Validate the token using Supabase
        user_response = supabase.auth.get_user(token)
        if not user_response or not user_response.user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        return {
            "id": user_response.user.id,
            "email": user_response.user.email,
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Auth failed: {str(e)}")

@router.get("/", response_model=List[DebateResponse])
async def list_debates(limit: int = 20):
    """Public feed of debates (no auth required for reading)"""
    # Get debates + join profile username
    res = (
        supabase.table("debates")
        .select("id, headline, content, stance, created_at, associated_type, associated_stock_id, associated_sector_id, profiles(username)")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    debates = res.data or []
    if not debates:
        return []

    # Resolve stock symbols and sector names (same pattern as frontend)
    stock_ids = [d["associated_stock_id"] for d in debates if d.get("associated_stock_id")]
    sector_ids = [d["associated_sector_id"] for d in debates if d.get("associated_sector_id")]

    stock_map = {}
    if stock_ids:
        sres = supabase.table("stocks").select("id, symbol").in_("id", stock_ids).execute()
        stock_map = {s["id"]: s["symbol"] for s in (sres.data or [])}

    sector_map = {}
    if sector_ids:
        sres = supabase.table("sectors").select("id, name").in_("id", sector_ids).execute()
        sector_map = {s["id"]: s["name"] for s in (sres.data or [])}

    result: List[DebateResponse] = []
    for d in debates:
        sym = None
        if d.get("associated_stock_id"):
            sym = stock_map.get(d["associated_stock_id"])
        elif d.get("associated_sector_id"):
            sym = sector_map.get(d["associated_sector_id"])

        result.append(
            DebateResponse(
                id=str(d["id"]),
                headline=d["headline"],
                content=d.get("content") or "",
                stance=d["stance"],
                associated_type=d.get("associated_type"),
                stock_symbol=sym,
                sector_name=None if sym else (sector_map.get(d.get("associated_sector_id")) if d.get("associated_sector_id") else None),
                username=d.get("profiles", {}).get("username", "Unknown") if d.get("profiles") else "Unknown",
                created_at=datetime.fromisoformat(d["created_at"].replace("Z", "+00:00")) if isinstance(d["created_at"], str) else d["created_at"],
                likes=0,
                comments_count=0,
            )
        )

    return result

@router.post("/", response_model=DebateResponse)
async def create_debate(
    payload: DebateCreateRequest,
    authorization: Optional[str] = Header(None),
):
    """Create a new debate. Requires valid Supabase access token."""
    user = await get_user_from_token(authorization)

    # Resolve associated ids
    associated_type = None
    associated_stock_id = None
    associated_sector_id = None

    if payload.stock_symbol:
        associated_type = "stock"
        stock_res = (
            supabase.table("stocks")
            .select("id")
            .eq("symbol", payload.stock_symbol)
            .maybe_single()
            .execute()
        )
        if stock_res.data:
            associated_stock_id = stock_res.data["id"]
        else:
            raise HTTPException(404, detail="Stock not found")
    elif payload.sector_name:
        associated_type = "sector"
        sector_res = (
            supabase.table("sectors")
            .select("id")
            .eq("name", payload.sector_name)
            .maybe_single()
            .execute()
        )
        if sector_res.data:
            associated_sector_id = sector_res.data["id"]
        else:
            raise HTTPException(404, detail="Sector not found")
    else:
        associated_type = "market"

    # Ensure a profile row exists (debates has FK to profiles.id)
    try:
        prof = (
            supabase.table("profiles")
            .select("id")
            .eq("id", user["id"])
            .maybe_single()
            .execute()
        )
        if not prof.data:
            basic = {
                "id": user["id"],
                "username": user.get("email") or f"user_{user['id'][:8]}",
            }
            supabase.table("profiles").insert(basic).execute()
    except Exception:
        pass  # best effort; the insert below will fail with real error if critical

    # Insert debate
    insert_data = {
        "user_id": user["id"],
        "headline": payload.headline,
        "content": payload.content or "",
        "stance": payload.stance,
        "associated_type": associated_type,
        "associated_stock_id": associated_stock_id,
        "associated_sector_id": associated_sector_id,
    }

    insert_res = supabase.table("debates").insert(insert_data).select().execute()
    if not insert_res.data:
        raise HTTPException(500, detail="Failed to create debate")

    new_debate = insert_res.data[0]

    # Get username for response
    profile_res = (
        supabase.table("profiles")
        .select("username")
        .eq("id", user["id"])
        .maybe_single()
        .execute()
    )
    username = profile_res.data["username"] if profile_res.data else user.get("email", "user").split("@")[0]

    # Resolve symbol for response
    stock_symbol = None
    if associated_stock_id:
        stock_res = supabase.table("stocks").select("symbol").eq("id", associated_stock_id).maybe_single().execute()
        stock_symbol = stock_res.data["symbol"] if stock_res.data else None

    sector_name = None
    if associated_sector_id:
        sec_res = supabase.table("sectors").select("name").eq("id", associated_sector_id).maybe_single().execute()
        sector_name = sec_res.data["name"] if sec_res.data else None

    return DebateResponse(
        id=str(new_debate["id"]),
        headline=new_debate["headline"],
        content=new_debate.get("content") or "",
        stance=new_debate["stance"],
        associated_type=associated_type,
        stock_symbol=stock_symbol,
        sector_name=sector_name,
        username=username,
        created_at=datetime.fromisoformat(new_debate["created_at"].replace("Z", "+00:00")) if isinstance(new_debate.get("created_at"), str) else new_debate["created_at"],
        likes=0,
        comments_count=0,
    )
