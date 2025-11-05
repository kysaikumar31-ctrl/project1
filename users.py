from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone


DATABASE_URL = "postgresql://postgres:9784@localhost:5432/HM"
SECRET_KEY = "tvytjuytuybyujtuguycuyxyuyfcyuyyu"
ALGORITHM = "HS256"
EXPIRE_MIN = 30

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/token")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    gmail = Column(String, unique=True)
    password = Column(String)

Base.metadata.create_all(bind=engine)


class UserCreate(BaseModel):
    name: str
    gmail: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def create_token(name: str):
    exp = datetime.now(timezone.utc) + timedelta(minutes=EXPIRE_MIN)
    return jwt.encode({"sub": name, "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)

def get_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        name = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]).get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.name == name).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

router = APIRouter()

@router.post("/register")
def register(data: UserCreate, db: Session = Depends(get_db)):
    hashed = pwd_context.hash(data.password)
    db.add(User(name=data.name, gmail=data.gmail, password=hashed))
    db.commit()
    return {"msg": "User created"}

@router.post("/token", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.name == form.username).first()
    if not user or not pwd_context.verify(form.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_token(user.name), "token_type": "bearer"}

@router.get("/me")
def me(user: User = Depends(get_user)):
    return {"id": user.id, "name": user.name, "gmail": user.gmail}

