from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.project import Project


async def get_projects(db: AsyncSession, client_id: int):
    result = await db.execute(
        select(Project).where(Project.client_id == client_id)
    )
    return result.scalars().all()