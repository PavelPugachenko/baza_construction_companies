from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models, schemas, database
from passlib.context import CryptContext
from datetime import datetime

app = FastAPI(title="Repair Service Platform")

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

# User registration
@app.post("/users/", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    # Check if user exists
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    db_user = models.User(
        email=user.email,
        password_hash=hash_password(user.password),
        role=models.Role(user.role),
        full_name=user.full_name,
        phone=user.phone
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Company profile creation (for companies)
@app.post("/companies/", response_model=schemas.CompanyProfileResponse)
def create_company_profile(
    company: schemas.CompanyProfileCreate,
    current_user_id: int,  # In real app, get from auth token
    db: Session = Depends(database.get_db)
):
    user = db.query(models.User).filter(models.User.id == current_user_id).first()
    if not user or user.role != models.Role.COMPANY:
        raise HTTPException(status_code=403, detail="Only companies can create profiles")
    
    existing_profile = db.query(models.CompanyProfile).filter(
        models.CompanyProfile.user_id == current_user_id
    ).first()
    if existing_profile:
        raise HTTPException(status_code=400, detail="Company profile already exists")
    
    db_company = models.CompanyProfile(
        user_id=current_user_id,
        company_name=company.company_name,
        description=company.description,
        services_offered=company.services_offered
    )
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company

# Get all companies (for clients to browse)
@app.get("/companies/", response_model=List[schemas.CompanyProfileResponse])
def get_all_companies(db: Session = Depends(database.get_db)):
    companies = db.query(models.CompanyProfile).all()
    return companies

# Get company by ID
@app.get("/companies/{company_id}", response_model=schemas.CompanyProfileResponse)
def get_company(company_id: int, db: Session = Depends(database.get_db)):
    company = db.query(models.CompanyProfile).filter(models.CompanyProfile.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

# Client creates an order
@app.post("/orders/", response_model=schemas.OrderResponse)
def create_order(
    order: schemas.OrderCreate,
    client_id: int,  # In real app, get from auth token
    db: Session = Depends(database.get_db)
):
    # Verify client exists
    client = db.query(models.User).filter(models.User.id == client_id).first()
    if not client or client.role != models.Role.CLIENT:
        raise HTTPException(status_code=403, detail="Only clients can create orders")
    
    # Verify company exists
    company = db.query(models.CompanyProfile).filter(models.CompanyProfile.id == order.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    db_order = models.Order(
        client_id=client_id,
        company_id=order.company_id,
        service_type=order.service_type,
        description=order.description,
        total_amount=order.total_amount
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

# Get client's orders
@app.get("/clients/{client_id}/orders", response_model=List[schemas.OrderResponse])
def get_client_orders(client_id: int, db: Session = Depends(database.get_db)):
    orders = db.query(models.Order).filter(models.Order.client_id == client_id).all()
    return orders

# Send message in order
@app.post("/messages/", response_model=schemas.MessageResponse)
def send_message(
    message: schemas.MessageCreate,
    sender_id: int,  # In real app, get from auth token
    db: Session = Depends(database.get_db)
):
    # Verify order exists
    order = db.query(models.Order).filter(models.Order.id == message.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Verify sender is part of the order
    if sender_id != order.client_id:
        company = db.query(models.CompanyProfile).filter(
            models.CompanyProfile.id == order.company_id
        ).first()
        if not company or company.user_id != sender_id:
            raise HTTPException(status_code=403, detail="Not authorized to send messages in this order")
    
    db_message = models.Message(
        order_id=message.order_id,
        sender_id=sender_id,
        content=message.content
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

# Get messages for an order
@app.get("/orders/{order_id}/messages", response_model=List[schemas.MessageResponse])
def get_order_messages(order_id: int, db: Session = Depends(database.get_db)):
    messages = db.query(models.Message).filter(models.Message.order_id == order_id).all()
    return messages

# Sign contract
@app.post("/orders/{order_id}/sign-contract")
def sign_contract(
    order_id: int,
    contract_url: str,
    db: Session = Depends(database.get_db)
):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.contract_signed = True
    order.contract_url = contract_url
    order.status = "in_progress"
    db.commit()
    db.refresh(order)
    return {"message": "Contract signed successfully", "order": order}

# Create review
@app.post("/reviews/", response_model=schemas.ReviewResponse)
def create_review(
    review: schemas.ReviewCreate,
    db: Session = Depends(database.get_db)
):
    order = db.query(models.Order).filter(models.Order.id == review.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Check if review already exists for this order
    existing_review = db.query(models.Review).filter(models.Review.order_id == review.order_id).first()
    if existing_review:
        raise HTTPException(status_code=400, detail="Review already exists for this order")
    
    db_review = models.Review(
        order_id=review.order_id,
        company_id=order.company_id,
        client_id=order.client_id,
        rating=review.rating,
        comment=review.comment
    )
    db.add(db_review)
    
    # Update company rating
    company = db.query(models.CompanyProfile).filter(models.CompanyProfile.id == order.company_id).first()
    company.total_reviews += 1
    company.rating = ((company.rating * (company.total_reviews - 1)) + review.rating) / company.total_reviews
    
    db.commit()
    db.refresh(db_review)
    return db_review

# OWNER: Get dashboard statistics
@app.get("/owner/dashboard/stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(db: Session = Depends(database.get_db)):
    total_clients = db.query(models.User).filter(models.User.role == models.Role.CLIENT).count()
    total_companies = db.query(models.User).filter(models.User.role == models.Role.COMPANY).count()
    total_orders = db.query(models.Order).count()
    contracts_signed = db.query(models.Order).filter(models.Order.contract_signed == True).count()
    contracts_pending = db.query(models.Order).filter(models.Order.contract_signed == False).count()
    
    return schemas.DashboardStats(
        total_clients=total_clients,
        total_companies=total_companies,
        total_orders=total_orders,
        contracts_signed=contracts_signed,
        contracts_pending=contracts_pending
    )

# OWNER: Get communication reports for all orders
@app.get("/owner/reports/communications", response_model=List[schemas.CommunicationReport])
def get_communication_reports(db: Session = Depends(database.get_db)):
    orders = db.query(models.Order).all()
    reports = []
    
    for order in orders:
        message_count = db.query(models.Message).filter(models.Message.order_id == order.id).count()
        last_message = db.query(models.Message).filter(
            models.Message.order_id == order.id
        ).order_by(models.Message.created_at.desc()).first()
        
        client = db.query(models.User).filter(models.User.id == order.client_id).first()
        company = db.query(models.CompanyProfile).filter(models.CompanyProfile.id == order.company_id).first()
        
        reports.append(schemas.CommunicationReport(
            order_id=order.id,
            client_name=client.full_name if client else "Unknown",
            company_name=company.company_name if company else "Unknown",
            message_count=message_count,
            last_message_at=last_message.created_at if last_message else None,
            contract_signed=order.contract_signed
        ))
    
    return reports

# OWNER: Get detailed communication for specific order
@app.get("/owner/orders/{order_id}/details")
def get_order_details_for_owner(order_id: int, db: Session = Depends(database.get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    messages = db.query(models.Message).filter(models.Message.order_id == order_id).all()
    client = db.query(models.User).filter(models.User.id == order.client_id).first()
    company = db.query(models.CompanyProfile).filter(models.CompanyProfile.id == order.company_id).first()
    
    return {
        "order": order,
        "client": client,
        "company": company,
        "messages": messages,
        "contract_signed": order.contract_signed,
        "contract_url": order.contract_url
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
