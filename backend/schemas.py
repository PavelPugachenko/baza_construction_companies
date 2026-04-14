from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone: Optional[str] = None

class UserCreate(UserBase):
    password: str
    role: str  # "client", "company", or "owner"

class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Company Profile schemas
class CompanyProfileBase(BaseModel):
    company_name: str
    description: Optional[str] = None
    services_offered: Optional[str] = None

class CompanyProfileCreate(CompanyProfileBase):
    pass

class CompanyProfileResponse(CompanyProfileBase):
    id: int
    user_id: int
    rating: float
    total_reviews: int
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Order schemas
class OrderBase(BaseModel):
    service_type: str
    description: Optional[str] = None
    total_amount: Optional[float] = None

class OrderCreate(OrderBase):
    company_id: int

class OrderResponse(OrderBase):
    id: int
    client_id: int
    company_id: int
    status: str
    contract_signed: bool
    contract_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Message schemas
class MessageBase(BaseModel):
    content: str

class MessageCreate(MessageBase):
    order_id: int

class MessageResponse(MessageBase):
    id: int
    order_id: int
    sender_id: int
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Review schemas
class ReviewBase(BaseModel):
    rating: int
    comment: Optional[str] = None

class ReviewCreate(ReviewBase):
    order_id: int

class ReviewResponse(ReviewBase):
    id: int
    order_id: int
    company_id: int
    client_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Owner dashboard schemas
class CommunicationReport(BaseModel):
    order_id: int
    client_name: str
    company_name: str
    message_count: int
    last_message_at: Optional[datetime] = None
    contract_signed: bool

class DashboardStats(BaseModel):
    total_clients: int
    total_companies: int
    total_orders: int
    contracts_signed: int
    contracts_pending: int
