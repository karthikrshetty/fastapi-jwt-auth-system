from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

# VERY IMPORTANT — this forces model import
from app.db import models  # noqa