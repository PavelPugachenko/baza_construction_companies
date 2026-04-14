from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class Role(enum.Enum):
    CLIENT = "client"
    COMPANY = "company"
    OWNER = "owner"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(SQLEnum(Role), nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    company_profile = relationship("CompanyProfile", back_populates="user", uselist=False)
    client_orders = relationship("Order", back_populates="client", foreign_keys="Order.client_id")
    messages_sent = relationship("Message", back_populates="sender", foreign_keys="Message.sender_id")

class CompanyProfile(Base):
    __tablename__ = "company_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    company_name = Column(String, nullable=False)
    description = Column(Text)
    rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)
    services_offered = Column(Text)  # JSON string with list of services
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="company_profile")
    orders = relationship("Order", back_populates="company")
    reviews = relationship("Review", back_populates="company")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    service_type = Column(String, nullable=False)
    description = Column(Text)
    status = Column(String, default="pending")  # pending, in_progress, completed, cancelled
    contract_signed = Column(Boolean, default=False)
    contract_url = Column(String)  # URL to signed contract document
    total_amount = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    client = relationship("User", back_populates="client_orders", foreign_keys=[client_id])
    company = relationship("CompanyProfile", back_populates="orders")
    messages = relationship("Message", back_populates="order")
    reviews = relationship("Review", back_populates="order")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", back_populates="messages")
    sender = relationship("User", back_populates="messages_sent", foreign_keys=[sender_id])

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("company_profiles.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", back_populates="reviews")
    company = relationship("CompanyProfile", back_populates="reviews")
    client = relationship("User", foreign_keys=[client_id])
