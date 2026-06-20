from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from app.config import supabase
from app.models import ProfileResponse

router = APIRouter(prefix="/profiles", tags=["profiles"])

async def get_user_from_token(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    token = authorization.replace("Bearer ", "").strip()
    try:
        user_response = supabase.auth.get_user(token)
        if not user_response or not user_response.user:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"id": user_response.user.id, "email": user_response.user.email}
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.get("/me", response_model=ProfileResponse)
async def get_my_profile(authorization: Optional[str] = Header(None)):
    """Get current authenticated user's profile (create basic one if missing)"""
    user = await get_user_from_token(authorization)

    profile_res = (
        supabase.table("profiles")
        .select("id, username, full_name, bio, investing_style, is_sebi_registered, avatar_url")
        .eq("id", user["id"])
        .maybe_single()
        .execute()
    )

    if profile_res.data:
        p = profile_res.data
        return ProfileResponse(
            id=p["id"],
            username=p["username"],
            full_name=p.get("full_name"),
            bio=p.get("bio"),
            investing_style=p.get("investing_style"),
            is_sebi_registered=p.get("is_sebi_registered", False),
            avatar_url=p.get("avatar_url"),
        )

    # Auto-create basic profile
    basic_profile = {
        "id": user["id"],
        "username": user.get("email", "user").split("@")[0] if user.get("email") else "user",
        "full_name": "New User",
    }
    insert_res = supabase.table("profiles").insert(basic_profile).execute()
    created = insert_res.data[0] if insert_res.data else basic_profile

    return ProfileResponse(
        id=created["id"],
        username=created["username"],
        full_name=created.get("full_name"),
    )
