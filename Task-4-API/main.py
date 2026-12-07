import os, hmac, hashlib, json
from fastapi import FastAPI, Header, HTTPException, Request, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, Column, Integer, String, UniqueConstraint
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY", "test-api-key-123")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "webhook-secret-123")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost/postgres")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Customer(Base):
    __tablename__ = "api_customers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    city = Column(String, default="")

Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- Auth: 401 if missing, 403 if wrong ---
def verify_api_key(x_api_key: str | None = Header(default=None)):
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="Missing API Key")
    if x_api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return True

class CustomerIn(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    city: str = ""

class CustomerOut(CustomerIn):
    id: int

def to_dict(c):
    return {"id": c.id, "name": c.name, "email": c.email, "city": c.city}

@app.post("/customers", status_code=201, dependencies=[Depends(verify_api_key)])
def create_customer(data: CustomerIn):
    db = SessionLocal()
    try:
        if db.query(Customer).filter_by(email=data.email).first():
            raise HTTPException(status_code=409, detail="Email already exists")
        c = Customer(name=data.name, email=data.email, city=data.city)
        db.add(c); db.commit(); db.refresh(c)
        return to_dict(c)
    finally:
        db.close()

@app.get("/customers", dependencies=[Depends(verify_api_key)])
def list_customers(page: int = Query(1, ge=1), per_page: int = Query(5, ge=1, le=100)):
    db = SessionLocal()
    try:
        offset = (page - 1) * per_page
        rows = db.query(Customer).offset(offset).limit(per_page).all()
        total = db.query(Customer).count()
        resp = JSONResponse(content={"page": page, "per_page": per_page, "total": total, "data": [to_dict(r) for r in rows]})
        resp.headers["X-RateLimit-Remaining"] = "10"
        return resp
    finally:
        db.close()

@app.get("/customers/{cid}", dependencies=[Depends(verify_api_key)])
def get_customer(cid: int):
    db = SessionLocal()
    try:
        c = db.query(Customer).filter_by(id=cid).first()
        if not c:
            raise HTTPException(status_code=404, detail="Not found")
        return to_dict(c)
    finally:
        db.close()

@app.put("/customers/{cid}", dependencies=[Depends(verify_api_key)])
def update_customer(cid: int, data: CustomerIn):
    db = SessionLocal()
    try:
        c = db.query(Customer).filter_by(id=cid).first()
        if not c:
            raise HTTPException(status_code=404, detail="Not found")
        dup = db.query(Customer).filter(Customer.email == data.email, Customer.id != cid).first()
        if dup:
            raise HTTPException(status_code=409, detail="Email already exists")
        c.name, c.email, c.city = data.name, data.email, data.city
        db.commit(); db.refresh(c)
        return to_dict(c)
    finally:
        db.close()

@app.delete("/customers/{cid}", dependencies=[Depends(verify_api_key)])
def delete_customer(cid: int):
    db = SessionLocal()
    try:
        c = db.query(Customer).filter_by(id=cid).first()
        if not c:
            raise HTTPException(status_code=404, detail="Not found")
        db.delete(c); db.commit()
        return {"deleted": True}
    finally:
        db.close()

# --- Webhook HMAC ---
@app.post("/webhooks/order-events")
async def webhook(request: Request):
    body = await request.body()
    sig = request.headers.get("X-Signature", "")
    expected = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise HTTPException(status_code=401, detail="Invalid signature")
    return {"status": "ok"}