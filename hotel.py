from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "postgresql://postgres:9784@localhost:5432/HM"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

class Hotel(Base):
    __tablename__ = "Hotelmanagement"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    room = Column(String)
    status = Column(String)

Base.metadata.create_all(bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class HotelSchema(BaseModel):
    name: str
    room: str
    status: str

class HotelItem(HotelSchema):
    id: int

@router.post("/", response_model=HotelItem)
def create_hotel(hotel: HotelSchema, db: Session = Depends(get_db)):
    new_hotel = Hotel(**hotel.model_dump())
    db.add(new_hotel)
    db.commit()
    return new_hotel

@router.get("/", response_model=list[HotelItem])
def get_hotels(db: Session = Depends(get_db)):
    return db.query(Hotel).all()

@router.get("/{hotel_id}", response_model=HotelItem)
def get_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")
    return hotel


@router.put("/{hotel_id}", response_model=HotelItem)
def update_hotel(hotel_id: int, updated: HotelSchema, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    hotel.name = updated.name
    hotel.room = updated.room
    hotel.status = updated.status

    db.commit()
    return hotel

@router.delete("/{hotel_id}")
def delete_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")
    db.delete(hotel)
    db.commit()
    return {"message": "Hotel deleted successfully"}
