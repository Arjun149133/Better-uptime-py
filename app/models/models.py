import uuid
import enum
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
from typing import Optional, List

class Website_Status(str, enum.Enum):
    UP = "UP"
    DOWN = "DOWN"
    MAINTENANCE = "MAINTENANCE"
    UNKNOWN = "UNKNOWN"

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True, index=True)
    username: str = Field(nullable=False, index=True, unique=True, max_length=100)
    email: Optional[str] = Field(default=None, nullable=True, unique=True)
    password: str

    websites: List["Website"] = Relationship(back_populates="user")

    created_at: datetime = Field(default_factory=datetime.now, nullable=False)


class Website(SQLModel, table=True):
    __tablename__ = "websites"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    url: str
    user_id: str = Field(foreign_key="users.id")

    ticks: List["Website_Ticks"] = Relationship(back_populates="website") 
    user: Optional[User] = Relationship(back_populates="websites")

    created_at: datetime = Field(default_factory=datetime.now, nullable=False)

class Region(SQLModel, table=True):
    __tablename__ = "regions"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    ticks: List["Website_Ticks"] = Relationship(back_populates="region")
    

class Website_Ticks(SQLModel, table=True):
    __tablename__ = "website_ticks"

    id: Optional[int] = Field(default=None, primary_key=True)
    website_id: int = Field(foreign_key="websites.id")
    region_id: int = Field(foreign_key="regions.id")
    response_time_ms: int
    status: Website_Status

    website: Optional[Website] = Relationship(back_populates="ticks")
    region: Optional[Region] = Relationship(back_populates="ticks") 

    created_at: datetime = Field(default_factory=datetime.now, nullable=False)


