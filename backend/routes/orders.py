"""
Order management routes for GramShree
Handle order creation, confirmation, and status updates
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import Order, ProductListing, User, OrderStatus, ListingStatus
from services.sms_service import sms_service
from typing import Optional, List
from datetime import datetime
import secrets
import string

router = APIRouter(prefix="/api/orders", tags=["orders"])


# Pydantic schemas
class OrderCreate(BaseModel):
    product_listing_id: int
    buyer_phone: str
    quantity_ordered: float
    delivery_address: Optional[str] = None
    delivery_landmark: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    product_name: str
    quantity_ordered: float
    total_price: float
    status: str
    confirmation_code: Optional[str]
    seller_name: str
    buyer_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True


def generate_confirmation_code() -> str:
    """Generate a 6-character alphanumeric code"""
    return ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))


@router.post("/", response_model=OrderResponse)
async def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    """
    Create a new order (buyer purchases a product)
    Generates confirmation code and notifies seller
    """
    # Get product listing
    listing = db.query(ProductListing).filter(
        ProductListing.id == order_data.product_listing_id
    ).first()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Product listing not found")
    
    if listing.status != ListingStatus.LIVE:
        raise HTTPException(status_code=400, detail="Product is not available for purchase")
    
    if order_data.quantity_ordered > listing.quantity:
        raise HTTPException(status_code=400, detail="Insufficient quantity available")
    
    # Get or create buyer
    buyer = db.query(User).filter(User.phone == order_data.buyer_phone).first()
    if not buyer:
        buyer = User(
            phone=order_data.buyer_phone,
            role="buyer",
            name=f"Buyer {order_data.buyer_phone[-4:]}"
        )
        db.add(buyer)
        db.commit()
        db.refresh(buyer)
    
    # Calculate total price
    total_price = listing.final_price * order_data.quantity_ordered
    
    # Generate confirmation code
    confirmation_code = generate_confirmation_code()
    
    # Create order
    order = Order(
        product_listing_id=listing.id,
        buyer_id=buyer.id,
        quantity_ordered=order_data.quantity_ordered,
        total_price=total_price,
        confirmation_code=confirmation_code,
        delivery_address=order_data.delivery_address,
        delivery_landmark=order_data.delivery_landmark,
        status=OrderStatus.AWAITING_CONFIRMATION
    )
    
    db.add(order)
    
    # Update listing quantity
    listing.quantity -= order_data.quantity_ordered
    if listing.quantity <= 0:
        listing.status = ListingStatus.SOLD
    
    db.commit()
    db.refresh(order)
    
    # Send SMS to seller
    seller = db.query(User).filter(User.id == listing.seller_id).first()
    if seller:
        await sms_service.send_order_notification(
            to_phone=seller.phone,
            code=confirmation_code,
            product=listing.product_name,
            buyer_name=buyer.name
        )
    
    return {
        "id": order.id,
        "product_name": listing.product_name,
        "quantity_ordered": order.quantity_ordered,
        "total_price": total_price,
        "status": order.status.value,
        "confirmation_code": confirmation_code,
        "seller_name": seller.name if seller else "Unknown",
        "buyer_name": buyer.name,
        "created_at": order.created_at
    }


@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    user_phone: str = Query(..., description="User's phone number"),
    role: str = Query("buyer", description="User role: buyer or seller"),
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get orders for a user (buyer or seller view)
    """
    user = db.query(User).filter(User.phone == user_phone).first()
    
    if not user:
        return []
    
    if role == "buyer":
        query = db.query(Order).filter(Order.buyer_id == user.id)
    else:  # seller
        # Get all orders for products sold by this user
        seller_listings = db.query(ProductListing).filter(
            ProductListing.seller_id == user.id
        ).all()
        listing_ids = [l.id for l in seller_listings]
        query = db.query(Order).filter(Order.product_listing_id.in_(listing_ids))
    
    if status:
        query = query.filter(Order.status == status.upper())
    
    orders = query.order_by(Order.created_at.desc()).all()
    
    # Format response
    response = []
    for order in orders:
        listing = db.query(ProductListing).filter(ProductListing.id == order.product_listing_id).first()
        seller = db.query(User).filter(User.id == listing.seller_id).first() if listing else None
        buyer = db.query(User).filter(User.id == order.buyer_id).first()
        
        response.append({
            "id": order.id,
            "product_name": listing.product_name if listing else "Unknown",
            "quantity_ordered": order.quantity_ordered,
            "total_price": order.total_price,
            "status": order.status.value,
            "confirmation_code": order.confirmation_code if order.status == OrderStatus.AWAITING_CONFIRMATION else None,
            "seller_name": seller.name if seller else "Unknown",
            "buyer_name": buyer.name if buyer else "Unknown",
            "created_at": order.created_at
        })
    
    return response


@router.get("/{order_id}")
async def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get detailed order information"""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    listing = db.query(ProductListing).filter(ProductListing.id == order.product_listing_id).first()
    seller = db.query(User).filter(User.id == listing.seller_id).first() if listing else None
    buyer = db.query(User).filter(User.id == order.buyer_id).first()
    
    return {
        "id": order.id,
        "product": {
            "name": listing.product_name,
            "unit": listing.unit,
            "price_per_unit": listing.final_price
        } if listing else None,
        "quantity_ordered": order.quantity_ordered,
        "total_price": order.total_price,
        "status": order.status.value,
        "confirmation_code": order.confirmation_code,
        "confirmed_at": order.confirmed_at,
        "seller": {
            "name": seller.name,
            "phone": seller.phone,
            "location": seller.location_landmark
        } if seller else None,
        "buyer": {
            "name": buyer.name,
            "phone": buyer.phone
        } if buyer else None,
        "delivery_address": order.delivery_address,
        "delivery_landmark": order.delivery_landmark,
        "payment_status": order.payment_status,
        "created_at": order.created_at
    }


@router.patch("/{order_id}/status")
async def update_order_status(
    order_id: int,
    new_status: str,
    db: Session = Depends(get_db)
):
    """Update order status"""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    try:
        order.status = OrderStatus(new_status.upper())
        
        if new_status.upper() == "CONFIRMED":
            order.confirmed_at = datetime.utcnow()
        
        db.commit()
        
        return {"status": "success", "new_status": order.status.value}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status value")
