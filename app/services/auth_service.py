from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.client import Client
from app.services.token_service import create_access_token, create_refresh_token
from app.cache.redis import redis_client


async def authenticate(db: AsyncSession, api_key: str):
    result = await db.execute(select(Client).where(Client.api_key == api_key))
    client = result.scalar_one_or_none()
    if not client:
        return None

    access = create_access_token(str(client.id))
    refresh = create_refresh_token(str(client.id))

    redis_client.set(f"refresh:{client.id}", refresh, ex=604800)

    return access, refresh