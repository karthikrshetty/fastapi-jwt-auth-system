from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.db.models.client import Client
from app.schemas.token import (
    TokenResponse,
    RefreshRequest,
    AccessTokenResponse,
)
from app.services.token_service import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.cache.redis import get_redis
from app.core.config import settings

router = APIRouter()


# 🔐 LOGIN → API KEY → ACCESS + REFRESH
@router.post("/token", response_model=TokenResponse)
async def login(
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
    x_api_key: str = Header(...),
):
    result = await db.execute(
        select(Client).where(Client.api_key == x_api_key)
    )
    client = result.scalar_one_or_none()

    if not client:
        raise HTTPException(status_code=403, detail="Invalid API Key")

    access_token = create_access_token(sub=str(client.id))
    refresh_token = create_refresh_token(sub=str(client.id))

    # 🔒 Store refresh token in Redis
    await redis.set(
        f"refresh:{client.id}",
        refresh_token,
        ex=60 * 60 * 24 * settings.REFRESH_TOKEN_EXPIRE_DAYS,
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


# 🔄 REFRESH → NEW ACCESS TOKEN
@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh_token(
    data: RefreshRequest,
    redis=Depends(get_redis),
):
    try:
        payload = decode_token(data.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")

    user_id = payload.get("sub")

    # 🔒 Check Redis to ensure token is valid (not revoked)
    stored = await redis.get(f"refresh:{user_id}")

    if not stored or (stored.decode() if isinstance(stored, bytes) else stored) != data.refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token revoked")

    new_access_token = create_access_token(sub=user_id)

    return {
        "access_token": new_access_token,
        "token_type": "bearer",
    }