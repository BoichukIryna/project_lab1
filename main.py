from fastapi import FastAPI, Depends, HTTPException, status, Query, Body, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List

from database import engine, SessionLocal
from models import Base, Policy, Client, Risk
from schemas import PolicyCreate, PolicyOut, ClientOut, RiskOut
from auth import get_db, get_current_user_role, require_admin

# Створюємо таблиці
Base.metadata.create_all(bind=engine)

# Кастомізація OpenAPI
app = FastAPI(
    title="Страхування життя та здоров'я API",
    description="Система управління страховими полісами з ролями",
    version="1.0.0",
    contact={
        "name": "Бойчук Ірина",
        "email": "boichuk.iryna@email.com",
    },
)

# Монтуємо статичні файли (HTML)
app.mount("/static", StaticFiles(directory="public", html=True), name="static")

#  HTML сторінка
@app.get("/", response_class=HTMLResponse)
def get_index():
    return FileResponse("public/index.html")

#  CRUD для Policy (поліси)
@app.post("/api/policies", response_model=PolicyOut, status_code=status.HTTP_201_CREATED)
def create_policy(
    policy: PolicyCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin)  # тільки адмін
):
    client = db.query(Client).filter(Client.id == policy.client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клієнт не знайдений")
    db_policy = Policy(**policy.model_dump())
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    return db_policy

@app.get("/api/policies", response_model=List[PolicyOut])
def get_policies(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    role: str = Depends(get_current_user_role)
):
    return db.query(Policy).offset(skip).limit(limit).all()

@app.get("/api/policies/{policy_id}", response_model=PolicyOut)
def get_policy(
    policy_id: int,
    db: Session = Depends(get_db),
    role: str = Depends(get_current_user_role)
):
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Поліс не знайдено")
    return policy

@app.put("/api/policies/{policy_id}", response_model=PolicyOut)
def update_policy(
    policy_id: int,
    policy_data: PolicyCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin)
):
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Поліс не знайдено")
    for key, value in policy_data.model_dump().items():
        setattr(policy, key, value)
    db.commit()
    db.refresh(policy)
    return policy

@app.delete("/api/policies/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_policy(
    policy_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin)
):
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Поліс не знайдено")
    db.delete(policy)
    db.commit()
    return

#  Допоміжні ендпоінти для клієнтів та ризиків
@app.get("/api/clients", response_model=List[ClientOut])
def get_clients(db: Session = Depends(get_db), role: str = Depends(get_current_user_role)):
    return db.query(Client).all()

@app.post("/api/clients")
def create_client(
    name: str,
    email: str,
    age: int,
    db: Session = Depends(get_db),
    role: str = Depends(require_admin)
):
    client = Client(name=name, email=email, age=age)
    db.add(client)
    db.commit()
    db.refresh(client)
    return client

@app.get("/api/risks", response_model=List[RiskOut])
def get_risks(db: Session = Depends(get_db), role: str = Depends(get_current_user_role)):
    return db.query(Risk).all()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)