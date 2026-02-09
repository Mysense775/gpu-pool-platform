from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Float, ForeignKey, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/gpupool")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    gpu_servers = relationship("GPUServer", back_populates="owner")
    transactions = relationship("Transaction", back_populates="user")
    login_attempts = relationship("LoginAttempt", back_populates="user")

class GPUServer(Base):
    __tablename__ = "gpu_servers"
    
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)
    hostname = Column(String)  # IP или домен
    port = Column(Integer, default=22)
    
    # GPU specs
    gpu_model = Column(String, nullable=False)  # RTX 3090, A100 и т.д.
    gpu_count = Column(Integer, default=1)
    vram_gb = Column(Integer)  # VRAM per GPU
    cuda_cores = Column(Integer)
    
    # Pricing
    price_per_hour = Column(Float, nullable=False)  # в рублях
    
    # Status
    status = Column(String, default="offline")  # offline, online, busy, maintenance
    is_active = Column(Boolean, default=True)
    
    # Connection
    ssh_key = Column(Text)  # приватный ключ для подключения
    
    # Stats
    total_earnings = Column(Float, default=0.0)
    total_hours_rented = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    owner = relationship("User", back_populates="gpu_servers")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String, nullable=False)  # deposit, withdrawal, earning, fee
    amount = Column(Float, nullable=False)
    currency = Column(String, default="RUB")  # RUB, USDT, BTC
    status = Column(String, default="pending")  # pending, completed, failed
    description = Column(String)
    metadata = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relations
    user = relationship("User", back_populates="transactions")

class LoginAttempt(Base):
    __tablename__ = "login_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    email = Column(String, nullable=False)
    ip_address = Column(String)
    user_agent = Column(String)
    success = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relations
    user = relationship("User", back_populates="login_attempts")

class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, unique=True, index=True)
    ip_address = Column(String)
    user_agent = Column(String)
    expires_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
