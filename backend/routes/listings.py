"""
Product listing routes for GramShree
CRUD operations for product listings
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import ProductListing, User, ListingStatus
from typing import Optional, List
from datetime import datetime

router = APIRouter(prefix="/api/listings", tags=["listings"])


# Pydantic schemas
class ListingCreate(BaseModel):
    product_name: str
    quantity: float
    unit: str
    location_landmark: str
    final_price: float
    description: Optional[str] = None


class ListingResponse(BaseModel):
    id: int
    product_name: str
    quantity: float
    unit: str
    final_price: float
    location_landmark: str
    seller_name: str
    seller_phone: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[ListingResponse])
async def get_listings(
    status: Optional[str] = Query("live"),
    product: Optional[str] = None,
    location: Optional[str] = None,
    max_price: Optional[float] = None,
    limit: int = Query(50, le=100),
    db: Session = Depends(get_db)
):
    """
    Get product listings with optional filters
    Used by buyers to browse marketplace
    """
    query = db.query(ProductListing).join(User, ProductListing.seller_id == User.id)
    
    # Filter by status
    if status:
        query = query.filter(ProductListing.status == status.upper())
    
    # Filter by product name
    if product:
        query = query.filter(ProductListing.product_name.ilike(f"%{product}%"))
    
    # Filter by location
    if location:
        query = query.filter(ProductListing.location_landmark.ilike(f"%{location}%"))
    
    # Filter by price
    if max_price:
        query = query.filter(ProductListing.final_price <= max_price)
    
    # Order by most recent first
    query = query.order_by(ProductListing.created_at.desc()).limit(limit)
    
    listings = query.all()
    
    # Format response
    response = []
    for listing in listings:
        seller = db.query(User).filter(User.id == listing.seller_id).first()
        response.append({
            "id": listing.id,
            "product_name": listing.product_name,
            "quantity": listing.quantity,
            "unit": listing.unit,
            "final_price": listing.final_price,
            "location_landmark": listing.location_landmark,
            "seller_name": seller.name if seller else "Unknown",
            "seller_phone": seller.phone if seller else "",
            "status": listing.status.value,
            "created_at": listing.created_at
        })
    
    return response


@router.get("/{listing_id}")
async def get_listing(listing_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific listing"""
    listing = db.query(ProductListing).filter(ProductListing.id == listing_id).first()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    seller = db.query(User).filter(User.id == listing.seller_id).first()
    
    return {
        "id": listing.id,
        "product_name": listing.product_name,
        "quantity": listing.quantity,
        "unit": listing.unit,
        "final_price": listing.final_price,
        "ai_suggested_price": listing.ai_suggested_price,
        "location_landmark": listing.location_landmark,
        "description": listing.description,
        "image_url": listing.image_url,
        "status": listing.status.value,
        "seller": {
            "name": seller.name,
            "phone": seller.phone,
            "location": seller.location_landmark
        } if seller else None,
        "created_at": listing.created_at
    }


@router.post("/", response_model=ListingResponse)
async def create_listing(
    listing_data: ListingCreate,
    seller_phone: str = Query(..., description="Seller's phone number"),
    db: Session = Depends(get_db)
):
    """
    Create a new product listing manually (web interface fallback)
    Used by literate sellers or helpers
    """
    # Get or create seller
    seller = db.query(User).filter(User.phone == seller_phone).first()
    
    if not seller:
        seller = User(
            phone=seller_phone,
            role="seller",
            location_landmark=listing_data.location_landmark
        )
        db.add(seller)
        db.commit()
        db.refresh(seller)
    
    # Create listing
    listing = ProductListing(
        seller_id=seller.id,
        product_name=listing_data.product_name,
        quantity=listing_data.quantity,
        unit=listing_data.unit,
        location_landmark=listing_data.location_landmark,
        final_price=listing_data.final_price,
        description=listing_data.description,
        status=ListingStatus.LIVE
    )
    
    db.add(listing)
    db.commit()
    db.refresh(listing)
    
    return {
        "id": listing.id,
        "product_name": listing.product_name,
        "quantity": listing.quantity,
        "unit": listing.unit,
        "final_price": listing.final_price,
        "location_landmark": listing.location_landmark,
        "seller_name": seller.name,
        "seller_phone": seller.phone,
        "status": listing.status.value,
        "created_at": listing.created_at
    }


@router.patch("/{listing_id}/status")
async def update_listing_status(
    listing_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """Update listing status (e.g., mark as sold or cancelled)"""
    listing = db.query(ProductListing).filter(ProductListing.id == listing_id).first()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    try:
        listing.status = ListingStatus(status.upper())
        db.commit()
        
        return {"status": "success", "new_status": listing.status.value}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status value")


@router.get("/seller/{seller_phone}")
async def get_seller_listings(seller_phone: str, db: Session = Depends(get_db)):
    """Get all listings for a specific seller (for seller dashboard)"""
    seller = db.query(User).filter(User.phone == seller_phone).first()
    
    if not seller:
        return []
    
    listings = db.query(ProductListing).filter(
        ProductListing.seller_id == seller.id
    ).order_by(ProductListing.created_at.desc()).all()
    
    return [
        {
            "id": l.id,
            "product_name": l.product_name,
            "quantity": l.quantity,
            "unit": l.unit,
            "final_price": l.final_price,
            "status": l.status.value,
            "created_at": l.created_at
        }
        for l in listings
    ]
