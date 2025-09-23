from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.models.models import User, Website, Website_Ticks, Website_Status
from app.core.config import get_session
from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencies import get_current_user
from pydantic import BaseModel

router = APIRouter()

class SignupSchema(BaseModel):
    username: str
    password: str

class SigninSchema(BaseModel):
    username: str
    password: str

class WebsiteCreateSchema(BaseModel):
    name: str
    url: str

class WebsiteStatusSchema(BaseModel):
    website_id: int
    url: str
    status: str
    average_response_time: float

@router.post("/signup")
def signup(data: SignupSchema, session: Session = Depends(get_session)):
    existed = session.exec(select(User).where(User.username == data.username)).first()
    if existed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists")
    
    user = User(username=data.username, password=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)

    return {"id": user.id, "username": user.username}

@router.post("/signin")
def signin(data: SigninSchema, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == data.username)).first()
    print("userpuka:", user)
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Creds")

    token = create_access_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer"}

@router.post("/website")
def create_website(data: WebsiteCreateSchema, curr_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    website = Website(name=data.name, url=data.url, user_id=curr_user.id)
    session.add(website)
    session.commit()
    session.refresh(website)

    return {"id": website.id, "name": website.name, "url": website.url}

@router.get("/status/{website_id}", response_model=WebsiteStatusSchema)
def get_website_status(website_id: str, current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    # 1️⃣ Fetch website and check ownership
    website = session.get(Website, website_id)
    print(website)
    if not website or website.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Website not found")

    # 2️⃣ Fetch latest 5 ticks
    ticks = session.exec(
        select(Website_Ticks)
        .where(Website_Ticks.website_id == website.id)
        .order_by(Website_Ticks.created_at.desc())
        .limit(5)
    ).all()

    if not ticks:
        return {"website_id": website.id, "url": website.url, "status": "UNKNOWN", "average_response_time": 0}

    # 3️⃣ Compute majority status
    status_counts = {}
    total_response_time = 0
    for tick in ticks:
        total_response_time += tick.response_time_ms
        status_counts[tick.status.value] = status_counts.get(tick.status.value, 0) + 1

    majority_status = max(status_counts, key=status_counts.get)
    avg_response_time = total_response_time / len(ticks)

    return {
        "website_id": website.id,
        "url": website.url,
        "status": majority_status,
        "average_response_time": round(avg_response_time, 2),
    }
