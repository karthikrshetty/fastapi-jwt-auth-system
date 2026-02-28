import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.base import Base
from app.api.deps import get_db as deps_get_db
from app.db.session import get_db as session_get_db
from app.cache.redis import get_redis
from app.db.models.role import Role
from app.db.models.client import Client
from app.db.models.project import Project


TEST_DATABASE_URL = "sqlite+aiosqlite://"

engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


class FakeRedis:
    def __init__(self):
        self.store = {}

    async def set(self, key, value, ex=None):
        self.store[key] = value

    async def get(self, key):
        return self.store.get(key)


fake_redis = FakeRedis()


async def override_get_redis():
    return fake_redis


@pytest.fixture(autouse=True)
def override_dependencies():
    app.dependency_overrides[deps_get_db] = override_get_db
    app.dependency_overrides[session_get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session", autouse=True)
async def prepare_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        role = Role(name="admin")
        session.add(role)
        await session.commit()
        await session.refresh(role)

        client = Client(
            name="test-client",
            api_key="super-secret-api-key",
            role_id=role.id,
        )
        session.add(client)
        await session.commit()
        await session.refresh(client)

        session.add_all([
            Project(name="Project Alpha", client_id=client.id),
            Project(name="Project Beta", client_id=client.id),
        ])
        await session.commit()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as ac:
        yield ac