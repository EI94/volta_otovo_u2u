import uvicorn
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from email_utils import send_invitation_email
import uuid
import os

DATABASE_URL = "postgresql://postgres:admin@localhost:5432/volta"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

app = FastAPI()
templates = Jinja2Templates(directory="app/templates")

class Prosumer(Base):
    __tablename__ = "prosumer"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    form_data = Column(JSON)
    invite_code = Column(String, unique=True, index=True)
    consumers = relationship("Consumer", back_populates="prosumer")

class Consumer(Base):
    __tablename__ = "consumer"
    id = Column(Integer, primary_key=True, index=True)
    prosumer_id = Column(Integer, ForeignKey('prosumer.id'))
    email = Column(String, unique=True, index=True)
    joined_at = Column(String)
    prosumer = relationship("Prosumer", back_populates="consumers")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def home(request: Request):
    return {"message": "Hello, World"}


@app.post("/invite_prosumer")
async def invite_prosumer(email: str = Form(...), db: SessionLocal = Depends(get_db)):
    invite_code = str(uuid.uuid4())
    new_prosumer = Prosumer(email=email, form_data={}, invite_code=invite_code)
    db.add(new_prosumer)
    db.commit()
    db.refresh(new_prosumer)
    invitation_link = f"http://localhost:8000/prosumer/{invite_code}"
    send_invitation_email(email, invitation_link)
    return {"message": "Invitation sent successfully"}

@app.get("/prosumer/{invite_code}", response_class=HTMLResponse)
async def prosumer_form(request: Request, invite_code: str, db: SessionLocal = Depends(get_db)):
    prosumer = db.query(Prosumer).filter(Prosumer.invite_code == invite_code).first()
    if not prosumer:
        raise HTTPException(status_code=404, detail="Prosumer not found")
    return templates.TemplateResponse("prosumer_form.html", {"request": request, "invite_code": invite_code})

@app.post("/prosumer/{invite_code}")
async def submit_prosumer(invite_code: str, email: str = Form(...), db: SessionLocal = Depends(get_db)):
    prosumer = db.query(Prosumer).filter(Prosumer.invite_code == invite_code).first()
    if not prosumer:
        raise HTTPException(status_code=404, detail="Prosumer not found")
    prosumer.email = email
    db.commit()
    return {"message": "Prosumer confirmed successfully", "invite_code": invite_code}

@app.get("/consumer/{invite_code}", response_class=HTMLResponse)
async def consumer_form(request: Request, invite_code: str, db: SessionLocal = Depends(get_db)):
    prosumer = db.query(Prosumer).filter(Prosumer.invite_code == invite_code).first()
    if not prosumer:
        raise HTTPException(status_code=404, detail="Prosumer not found")
    return templates.TemplateResponse("consumer_form.html", {"request": request, "invite_code": invite_code})

@app.post("/consumer/{invite_code}")
async def submit_consumer(invite_code: str, email: str = Form(...), db: SessionLocal = Depends(get_db)):
    prosumer = db.query(Prosumer).filter(Prosumer.invite_code == invite_code).first()
    if not prosumer:
        raise HTTPException(status_code=404, detail="Prosumer not found")
    new_consumer = Consumer(prosumer_id=prosumer.id, email=email)
    db.add(new_consumer)
    db.commit()
    return {"message": "Consumer registered successfully"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)