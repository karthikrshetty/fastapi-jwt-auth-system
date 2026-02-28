from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    api_key: str = Column(String, unique=True)
    role_id = Column(Integer, ForeignKey("roles.id"))

    role = relationship("Role")
    projects = relationship("Project", back_populates="client")