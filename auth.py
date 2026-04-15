from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Client

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user_role(role_header: str = None):
    if role_header is None:
        return "user"  # за замовчуванням
    if role_header not in ["user", "admin"]:
        raise HTTPException(status_code=400, detail="Невірна роль")
    return role_header

def require_admin(role: str = Depends(get_current_user_role)):
    if role != "admin":
        raise HTTPException(status_code=403, detail="Тільки для адміністратора")
    return role