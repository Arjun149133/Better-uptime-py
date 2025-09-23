from sqlmodel import SQLModel, create_engine, Session
from dotenv import load_dotenv
from app.models.models import User, Website, Website_Ticks, Region, Website_Status
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/db")

engine = create_engine(DATABASE_URL, echo=True)

def init_db():
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session