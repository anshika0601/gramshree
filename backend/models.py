"""
SQLAlchemy ORM models for GramShree platform
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum

class UserRole(str, enum.Enum):
    SELLER = "seller"
    BUYER = "buyer"
    LOGISTICS = "logistics"
    ADMIN = "admin"

class ListingStatus(str, enum.Enum):
    PROCESSING = "processing"
    PENDING = "pending"
    LIVE = "live"
    SOLD = "sold"
    CANCELLED = "cancelled"

class OrderStatus(str, enum.Enum):
    AWAITING_CONFIRMATION = "awaiting_confirmation"
    CONFIRMED = "confirmed"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class JobStatus(str, enum.Enum):
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(15), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.SELLER)
    location_landmark = Column(String(200), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    voice_listings = relationship("VoiceListing", back_populates="user")
    orders_as_buyer = relationship("Order", back_populates="buyer", foreign_keys="Order.buyer_id")
    logistics_jobs = relationship("LogisticsJob", back_populates="driver")


class VoiceListing(Base):
    __tablename__ = "voice_listings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    phone_number = Column(String(15), nullable=False)  # Caller's number
    audio_url = Column(String(500), nullable=True)  # Twilio recording URL
    transcribed_text = Column(Text, nullable=True)
    extracted_product = Column(String(100), nullable=True)
    extracted_quantity = Column(Float, nullable=True)
    extracted_unit = Column(String(20), nullable=True)
    extracted_location = Column(String(200), nullable=True)
    status = Column(Enum(ListingStatus), default=ListingStatus.PROCESSING)
    created_at = Column(DateTime, server_default=func.now())
    processed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="voice_listings")
    product_listing = relationship("ProductListing", back_populates="voice_listing", uselist=False)


class ProductListing(Base):
    __tablename__ = "product_listings"
    
    id = Column(Integer, primary_key=True, index=True)
    voice_listing_id = Column(Integer, ForeignKey("voice_listings.id"), nullable=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Product details
    product_name = Column(String(100), nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)  # kg, liter, dozen, etc.
    
    # Pricing
    ai_suggested_price = Column(Float, nullable=True)
    final_price = Column(Float, nullable=False)  # Per unit
    
    # Location
    location_landmark = Column(String(200), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Status
    status = Column(Enum(ListingStatus), default=ListingStatus.PENDING)
    
    # Description
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    voice_listing = relationship("VoiceListing", back_populates="product_listing")
    seller = relationship("User", foreign_keys=[seller_id])
    orders = relationship("Order", back_populates="product_listing")


class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    product_listing_id = Column(Integer, ForeignKey("product_listings.id"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Order details
    quantity_ordered = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    
    # Confirmation (for voice-based sellers)
    confirmation_code = Column(String(6), unique=True, nullable=True)  # e.g., "A1B2C3"
    confirmed_at = Column(DateTime, nullable=True)
    
    # Payment
    payment_id = Column(String(100), nullable=True)  # Razorpay payment ID
    payment_status = Column(String(20), default="pending")  # pending, completed, failed
    
    # Order status
    status = Column(Enum(OrderStatus), default=OrderStatus.AWAITING_CONFIRMATION)
    
    # Delivery
    delivery_address = Column(Text, nullable=True)
    delivery_landmark = Column(String(200), nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    # Relationships
    product_listing = relationship("ProductListing", back_populates="orders")
    buyer = relationship("User", back_populates="orders_as_buyer", foreign_keys=[buyer_id])
    logistics_job = relationship("LogisticsJob", back_populates="order", uselist=False)


class LogisticsJob(Base):
    __tablename__ = "logistics_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Pickup details
    pickup_landmark = Column(String(200), nullable=False)
    pickup_latitude = Column(Float, nullable=True)
    pickup_longitude = Column(Float, nullable=True)
    
    # Route optimization
    cluster_id = Column(String(50), nullable=True)  # For grouping pickups
    sequence_order = Column(Integer, nullable=True)  # Order in route
    
    # Verification
    qr_code = Column(String(100), unique=True, nullable=False)
    qr_scanned = Column(Boolean, default=False)
    scanned_at = Column(DateTime, nullable=True)
    
    # Status
    status = Column(Enum(JobStatus), default=JobStatus.ASSIGNED)
    
    # Timestamps
    assigned_at = Column(DateTime, server_default=func.now())
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    order = relationship("Order", back_populates="logistics_job")
    driver = relationship("User", back_populates="logistics_jobs", foreign_keys=[driver_id])

