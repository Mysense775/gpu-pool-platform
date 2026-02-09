from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
import os

from models import Base, engine, get_db, User, GPUServer, Transaction, Session as UserSession
from schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    GPUServerCreate, GPUServerUpdate, GPUServerResponse,
    TransactionResponse, DashboardStats, UserStats
)
from auth import (
    get_password_hash, verify_password, create_access_token, create_refresh_token,
    get_current_user, get_current_active_user, get_current_admin,
    log_login_attempt, check_login_attempts, decode_token
)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GPU Pool Platform API",
    description="API для платформы агрегации GPU-мощностей",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# Helper functions
def get_client_ip(request: Request) -> str:
    if "x-forwarded-for" in request.headers:
        return request.headers["x-forwarded-for"].split(",")[0].strip()
    return request.client.host

# Health check
@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}

# AUTHENTICATION ENDPOINTS

@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, request: Request, db: Session = Depends(get_db)):
    # Check if user exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@app.post("/auth/login", response_model=Token)
def login(user_data: UserLogin, request: Request, db: Session = Depends(get_db)):
    client_ip = get_client_ip(request)
    user_agent = request.headers.get("user-agent", "")
    
    # Check for brute force
    if not check_login_attempts(db, user_data.email, client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed attempts. Please try again later."
        )
    
    # Find user
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        log_login_attempt(db, user_data.email, client_ip, user_agent, False)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(status_code=400, detail="User account is deactivated")
    
    # Create tokens
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})
    
    # Save session
    session = UserSession(
        user_id=user.id,
        token=access_token,
        ip_address=client_ip,
        user_agent=user_agent,
        expires_at=datetime.utcnow() + timedelta(days=1)
    )
    db.add(session)
    db.commit()
    
    # Log successful login
    log_login_attempt(db, user_data.email, client_ip, user_agent, True, user.id)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@app.post("/auth/refresh", response_model=Token)
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    
    # Create new tokens
    new_access_token = create_access_token(data={"sub": user.email})
    new_refresh_token = create_refresh_token(data={"sub": user.email})
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }

@app.post("/auth/logout")
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Deactivate all user sessions
    db.query(UserSession).filter(
        UserSession.user_id == current_user.id,
        UserSession.is_active == True
    ).update({"is_active": False})
    db.commit()
    
    return {"message": "Successfully logged out"}

# USER ENDPOINTS

@app.get("/users/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    return current_user

@app.get("/users/me/stats", response_model=UserStats)
def get_user_stats(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    gpu_count = db.query(GPUServer).filter(GPUServer.owner_id == current_user.id).count()
    active_gpu = db.query(GPUServer).filter(
        GPUServer.owner_id == current_user.id,
        GPUServer.status == "online"
    ).count()
    
    # Calculate balance from transactions
    balance = 0.0
    earnings = 0.0
    
    return UserStats(
        balance=balance,
        total_earnings=earnings,
        gpu_servers_count=gpu_count,
        active_servers=active_gpu
    )

# GPU SERVER ENDPOINTS

@app.post("/gpu-servers", response_model=GPUServerResponse, status_code=status.HTTP_201_CREATED)
def create_gpu_server(
    server: GPUServerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    db_server = GPUServer(
        **server.dict(),
        owner_id=current_user.id,
        status="offline"
    )
    db.add(db_server)
    db.commit()
    db.refresh(db_server)
    return db_server

@app.get("/gpu-servers", response_model=List[GPUServerResponse])
def list_gpu_servers(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    servers = db.query(GPUServer).filter(GPUServer.owner_id == current_user.id).all()
    return servers

@app.get("/gpu-servers/{server_id}", response_model=GPUServerResponse)
def get_gpu_server(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    server = db.query(GPUServer).filter(
        GPUServer.id == server_id,
        GPUServer.owner_id == current_user.id
    ).first()
    
    if not server:
        raise HTTPException(status_code=404, detail="GPU server not found")
    
    return server

@app.put("/gpu-servers/{server_id}", response_model=GPUServerResponse)
def update_gpu_server(
    server_id: int,
    server_update: GPUServerUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    server = db.query(GPUServer).filter(
        GPUServer.id == server_id,
        GPUServer.owner_id == current_user.id
    ).first()
    
    if not server:
        raise HTTPException(status_code=404, detail="GPU server not found")
    
    for field, value in server_update.dict(exclude_unset=True).items():
        setattr(server, field, value)
    
    db.commit()
    db.refresh(server)
    return server

@app.delete("/gpu-servers/{server_id}")
def delete_gpu_server(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    server = db.query(GPUServer).filter(
        GPUServer.id == server_id,
        GPUServer.owner_id == current_user.id
    ).first()
    
    if not server:
        raise HTTPException(status_code=404, detail="GPU server not found")
    
    db.delete(server)
    db.commit()
    
    return {"message": "GPU server deleted successfully"}

# ADMIN ENDPOINTS

@app.get("/admin/stats", response_model=DashboardStats)
def get_admin_stats(current_user: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_servers = db.query(GPUServer).count()
    
    return DashboardStats(
        total_users=total_users,
        total_gpu_servers=total_servers,
        total_earnings=0.0,
        active_rentals=0
    )

@app.get("/admin/users", response_model=List[UserResponse])
def list_all_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).offset(skip).limit(limit).all()
    return users

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
