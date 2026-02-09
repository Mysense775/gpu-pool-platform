from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    
    @validator('password')
    def password_complexity(cls, v):
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        if not any(char.isalpha() for char in v):
            raise ValueError('Password must contain at least one letter')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    email: Optional[str] = None

# GPU Server schemas
class GPUServerBase(BaseModel):
    name: str
    hostname: str
    port: int = 22
    gpu_model: str
    gpu_count: int = 1
    vram_gb: Optional[int] = None
    cuda_cores: Optional[int] = None
    price_per_hour: float

class GPUServerCreate(GPUServerBase):
    ssh_key: Optional[str] = None

class GPUServerUpdate(BaseModel):
    name: Optional[str] = None
    price_per_hour: Optional[float] = None
    is_active: Optional[bool] = None

class GPUServerResponse(GPUServerBase):
    id: int
    owner_id: int
    status: str
    is_active: bool
    total_earnings: float
    total_hours_rented: float
    created_at: datetime
    
    class Config:
        from_attributes = True

# Transaction schemas
class TransactionBase(BaseModel):
    type: str
    amount: float
    currency: str = "RUB"
    description: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Stats schemas
class DashboardStats(BaseModel):
    total_users: int
    total_gpu_servers: int
    total_earnings: float
    active_rentals: int

class UserStats(BaseModel):
    balance: float
    total_earnings: float
    gpu_servers_count: int
    active_servers: int
