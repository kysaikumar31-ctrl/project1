from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "postgresql://postgres:9784@localhost:5432/HM"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

class Resto(Base):
    __tablename__ = "restaurent"
    id = Column(Integer, primary_key=True, index=True)
    table_num = Column(Integer, unique=True)
    capacity = Column(Integer)
    status = Column(String)

Base.metadata.create_all(bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class RestoSchema(BaseModel):
    id: int
    table_num: int
    capacity: int
    status: str

    class Config:
        orm_mode = True

@router.get("/", response_model=list[RestoSchema])
def get_resto(db: Session = Depends(get_db)):
    return db.query(Resto).all()

@router.post("/", response_model=RestoSchema)
def create_resto(item: RestoSchema, db: Session = Depends(get_db)):
    db_resto = Resto(**item.dict())
    db.add(db_resto)
    db.commit()
    db.refresh(db_resto)
    return db_resto

@router.get("/{resto_id}", response_model=RestoSchema)
def get_resto_by_id(resto_id: int, db: Session = Depends(get_db)):
    resto_item = db.query(Resto).filter(Resto.id == resto_id).first()
    if not resto_item:
        raise HTTPException(status_code=404, detail="Resto not found")
    return resto_item

@router.put("/{resto_id}", response_model=RestoSchema)
def update_resto(resto_id: int, item: RestoSchema, db: Session = Depends(get_db)):
    resto_item = db.query(Resto).filter(Resto.id == resto_id).first()
    if not resto_item:
        raise HTTPException(status_code=404, detail="Resto not found")
    for key, value in item.dict().items():
        setattr(resto_item, key, value)
    db.commit()
    return resto_item

@router.delete("/{resto_id}")
def delete_resto(resto_id: int, db: Session = Depends(get_db)):
    resto_item = db.query(Resto).filter(Resto.id == resto_id).first()
    if not resto_item:
        raise HTTPException(status_code=404, detail="Resto not found")
    db.delete(resto_item)
    db.commit()
    return {"message": f"Resto with ID {resto_id} has been deleted"}