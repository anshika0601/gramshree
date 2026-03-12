"""
Logistics routes for GramShree
Manage pickup jobs, route optimization, and QR verification
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import LogisticsJob, Order, ProductListing, User, JobStatus, OrderStatus
from services.logistics_service import logistics_service, PickupPoint
from typing import List, Optional
from datetime import datetime

router = APIRouter(prefix="/api/logistics", tags=["logistics"])


# Pydantic schemas
class JobResponse(BaseModel):
    id: int
    order_id: int
    product_name: str
    quantity: float
    pickup_landmark: str
    sequence_order: Optional[int]
    qr_code: str
    status: str
    
    class Config:
        from_attributes = True


@router.get("/jobs")
async def get_logistics_jobs(
    driver_phone: str = Query(..., description="Driver's phone number"),
    status: Optional[str] = Query("assigned"),
    db: Session = Depends(get_db)
):
    """
    Get assigned pickup jobs for a driver
    Returns jobs with route optimization
    """
    # Get driver
    driver = db.query(User).filter(User.phone == driver_phone).first()
    
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    # Get jobs
    query = db.query(LogisticsJob).filter(LogisticsJob.driver_id == driver.id)
    
    if status:
        query = query.filter(LogisticsJob.status == status.upper())
    
    jobs = query.order_by(LogisticsJob.sequence_order).all()
    
    # Format response
    response = []
    for job in jobs:
        order = db.query(Order).filter(Order.id == job.order_id).first()
        listing = db.query(ProductListing).filter(
            ProductListing.id == order.product_listing_id
        ).first() if order else None
        
        response.append({
            "id": job.id,
            "order_id": job.order_id,
            "product_name": listing.product_name if listing else "Unknown",
            "quantity": order.quantity_ordered if order else 0,
            "pickup_landmark": job.pickup_landmark,
            "pickup_latitude": job.pickup_latitude,
            "pickup_longitude": job.pickup_longitude,
            "sequence_order": job.sequence_order,
            "qr_code": job.qr_code,
            "qr_scanned": job.qr_scanned,
            "status": job.status.value
        })
    
    return response


@router.post("/jobs/{job_id}/scan")
async def scan_qr_code(
    job_id: int,
    scanned_code: str,
    db: Session = Depends(get_db)
):
    """
    Verify QR code scan at pickup location
    Marks job as in-progress or completed
    """
    job = db.query(LogisticsJob).filter(LogisticsJob.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Verify QR code matches
    if job.qr_code != scanned_code:
        raise HTTPException(status_code=400, detail="Invalid QR code")
    
    # Update job status
    job.qr_scanned = True
    job.scanned_at = datetime.utcnow()
    
    if job.status == JobStatus.ASSIGNED:
        job.status = JobStatus.IN_PROGRESS
        job.started_at = datetime.utcnow()
    
    # Update order status
    order = db.query(Order).filter(Order.id == job.order_id).first()
    if order:
        order.status = OrderStatus.PICKED_UP
    
    db.commit()
    
    return {
        "status": "success",
        "message": "QR code verified successfully",
        "job_status": job.status.value
    }


@router.patch("/jobs/{job_id}/status")
async def update_job_status(
    job_id: int,
    new_status: str,
    db: Session = Depends(get_db)
):
    """Update logistics job status"""
    job = db.query(LogisticsJob).filter(LogisticsJob.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    try:
        job.status = JobStatus(new_status.upper())
        
        if new_status.upper() == "IN_PROGRESS":
            job.started_at = datetime.utcnow()
        elif new_status.upper() == "COMPLETED":
            job.completed_at = datetime.utcnow()
            
            # Update order status to in_transit
            order = db.query(Order).filter(Order.id == job.order_id).first()
            if order:
                order.status = OrderStatus.IN_TRANSIT
        
        db.commit()
        
        return {"status": "success", "new_status": job.status.value}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status value")


@router.post("/optimize_route")
async def optimize_route(driver_phone: str = Query(...), db: Session = Depends(get_db)):
    """
    Optimize pickup route for a driver's assigned jobs
    Uses logistics clustering algorithm
    """
    driver = db.query(User).filter(User.phone == driver_phone).first()
    
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    # Get assigned jobs
    jobs = db.query(LogisticsJob).filter(
        LogisticsJob.driver_id == driver.id,
        LogisticsJob.status == JobStatus.ASSIGNED
    ).all()
    
    if not jobs:
        return {"status": "no_jobs", "message": "No jobs to optimize"}
    
    # Convert to PickupPoint objects
    pickup_points = []
    for job in jobs:
        order = db.query(Order).filter(Order.id == job.order_id).first()
        pickup_points.append(PickupPoint(
            id=job.id,
            landmark=job.pickup_landmark,
            latitude=job.pickup_latitude,
            longitude=job.pickup_longitude,
            quantity=order.quantity_ordered if order else 0
        ))
    
    # Optimize route
    optimized = logistics_service.optimize_route(pickup_points)
    
    # Update sequence order in database
    for idx, point in enumerate(optimized):
        job = db.query(LogisticsJob).filter(LogisticsJob.id == point.id).first()
        if job:
            job.sequence_order = idx + 1
    
    db.commit()
    
    return {
        "status": "success",
        "route": [
            {
                "job_id": p.id,
                "landmark": p.landmark,
                "sequence": idx + 1
            }
            for idx, p in enumerate(optimized)
        ]
    }


@router.post("/assign_jobs")
async def assign_jobs_to_drivers(db: Session = Depends(get_db)):
    """
    Auto-assign confirmed orders to available drivers
    Creates logistics jobs with QR codes
    """
    # Get confirmed orders without logistics jobs
    confirmed_orders = db.query(Order).filter(
        Order.status == OrderStatus.CONFIRMED
    ).all()
    
    if not confirmed_orders:
        return {"status": "no_orders", "message": "No confirmed orders to assign"}
    
    # Get available drivers
    drivers = db.query(User).filter(User.role == "logistics").all()
    
    if not drivers:
        raise HTTPException(status_code=400, detail="No drivers available")
    
    # Simple round-robin assignment (production would use better logic)
    jobs_created = 0
    for idx, order in enumerate(confirmed_orders):
        # Check if already has logistics job
        existing = db.query(LogisticsJob).filter(LogisticsJob.order_id == order.id).first()
        if existing:
            continue
        
        # Get pickup location from product listing
        listing = db.query(ProductListing).filter(
            ProductListing.id == order.product_listing_id
        ).first()
        
        if not listing:
            continue
        
        # Assign to driver (round-robin)
        driver = drivers[idx % len(drivers)]
        
        # Generate QR code
        qr_code = logistics_service.generate_qr_code(order.id)
        
        # Create logistics job
        job = LogisticsJob(
            order_id=order.id,
            driver_id=driver.id,
            pickup_landmark=listing.location_landmark,
            pickup_latitude=listing.latitude,
            pickup_longitude=listing.longitude,
            qr_code=qr_code,
            status=JobStatus.ASSIGNED
        )
        
        db.add(job)
        jobs_created += 1
    
    db.commit()
    
    return {
        "status": "success",
        "jobs_created": jobs_created,
        "message": f"Assigned {jobs_created} jobs to {len(drivers)} drivers"
    }


# Empty __init__.py
