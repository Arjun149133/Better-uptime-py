import uuid
from sqlmodel import Field, SQLModel
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    username: str = Field(nullable=False, index=True, unique=True, max_length=100)
    password: str
    created_at: datetime = Field(default_factory=datetime.now)
