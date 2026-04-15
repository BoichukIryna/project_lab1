from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    age = Column(Integer)
    role = Column(String, default="user")  # "admin" або "user"

    policies = relationship("Policy", back_populates="client")

class Risk(Base):
    __tablename__ = "risks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)  # наприклад, "COVID-19", "Травма"
    severity = Column(String)  # "high", "medium", "low"

class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_number = Column(String, unique=True, index=True)
    sum_insured = Column(Float)  # страхова сума
    client_id = Column(Integer, ForeignKey("clients.id"))

    client = relationship("Client", back_populates="policies")