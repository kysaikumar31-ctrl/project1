from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from enum import Enum
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "postgresql://postgres:9784@localhost:5432/HM"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

class HousekeepingTask(Base):
    __tablename__ = "housekeepingtask"
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, unique=True)
    staff_id = Column(Integer, unique=True)
    status = Column(String)

Base.metadata.create_all(bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class TaskStatus(str, Enum):
    pending = "pending"
    completed = "completed"

class TaskCreate(BaseModel):
    room_id: int
    staff_id: int

class TaskUpdate(BaseModel):
    status: TaskStatus

@router.post("/", response_model=dict)
def assign_task(task: TaskCreate, db: Session = Depends(get_db)):
    new_task = HousekeepingTask(
        room_id=task.room_id,
        staff_id=task.staff_id,
        status=TaskStatus.pending.value
    )
    db.add(new_task)
    try:
        db.commit()
        db.refresh(new_task)
    except Exception:
        raise HTTPException(status_code=400, detail="Task creation failed. Possibly duplicate room or staff ID.")
    return {"message": "Task assigned", "task_id": new_task.id}

@router.put("/{task_id}", response_model=dict)
def update_task(task_id: int, update: TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(HousekeepingTask).filter(HousekeepingTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.status = update.status.value
    db.commit()
    return {"message": f"Task {task_id} updated to {update.status}"}

@router.get("/", response_model=list[dict])
def list_tasks(db: Session = Depends(get_db)):
    tasks = db.query(HousekeepingTask).all()
    return [{"id": t.id, "room_id": t.room_id,


             "staff_id": t.staff_id, "status": t.status} for t in tasks]