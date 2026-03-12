"""
Voice interaction routes for GramShree
Handles Twilio webhooks and voice listing processing
"""
from fastapi import APIRouter, Depends, HTTPException, Form, Request
from sqlalchemy.orm import Session
from database import get_db
from models import VoiceListing, ProductListing, User, ListingStatus, UserRole
from services.stt_service import stt_service
from services.nlp_service import nlp_service
from services.pricing_service import pricing_service
from services.sms_service import sms_service
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/webhook")
async def voice_webhook(
    request: Request,
    CallSid: str = Form(...),
    From: str = Form(...),
    RecordingUrl: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Twilio webhook endpoint for incoming voice calls
    Receives call data and initiates STT processing
    
    Args:
        CallSid: Twilio call session ID
        From: Caller's phone number
        RecordingUrl: URL to the recorded audio (if available)
    """
    logger.info(f"Voice webhook received from {From}, Call: {CallSid}")
    
    # Get or create user
    user = db.query(User).filter(User.phone == From).first()
    if not user:
        user = User(
            phone=From,
            role=UserRole.SELLER,
            name=f"Seller {From[-4:]}"  # Temporary name
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Create voice listing record
    voice_listing = VoiceListing(
        user_id=user.id,
        phone_number=From,
        audio_url=RecordingUrl,
        status=ListingStatus.PROCESSING
    )
    db.add(voice_listing)
    db.commit()
    db.refresh(voice_listing)
    
    # If recording URL available, process it asynchronously
    if RecordingUrl:
        try:
            # Transcribe audio
            transcription = await stt_service.transcribe_audio(RecordingUrl, language="hi")
            
            if transcription:
                voice_listing.transcribed_text = transcription["text"]
                db.commit()
                
                # Process the listing
                await process_listing_internal(voice_listing.id, db)
            else:
                voice_listing.status = ListingStatus.CANCELLED
                db.commit()
                await sms_service.send_sms(
                    From,
                    "GramShree: Audio samajh nahi aayi. Kripya dobara call karen aur saaf bolen."
                )
        except Exception as e:
            logger.error(f"Voice processing error: {e}")
            voice_listing.status = ListingStatus.CANCELLED
            db.commit()
    
    # Return TwiML response to prompt user or thank them
    twiml_response = """<?xml version="1.0" encoding="UTF-8"?>
    <Response>
        <Say language="hi-IN">Dhanyavaad. Aapki listing process ho rahi hai. Aapko SMS milega.</Say>
    </Response>"""
    
    return twiml_response


@router.post("/process_listing/{listing_id}")
async def process_listing(listing_id: int, db: Session = Depends(get_db)):
    """
    Process a voice listing through NLP and pricing pipeline
    Can be called manually or triggered by webhook
    """
    return await process_listing_internal(listing_id, db)


async def process_listing_internal(listing_id: int, db: Session):
    """Internal function to process voice listing"""
    voice_listing = db.query(VoiceListing).filter(VoiceListing.id == listing_id).first()
    
    if not voice_listing:
        raise HTTPException(status_code=404, detail="Voice listing not found")
    
    if not voice_listing.transcribed_text:
        raise HTTPException(status_code=400, detail="No transcribed text available")
    
    # Extract entities using NLP
    entities = nlp_service.extract_entities(voice_listing.transcribed_text)
    
    voice_listing.extracted_product = entities["product"]
    voice_listing.extracted_quantity = entities["quantity"]
    voice_listing.extracted_unit = entities["unit"]
    voice_listing.extracted_location = entities["location_landmark"]
    voice_listing.processed_at = datetime.utcnow()
    
    # Check if extraction was successful
    if not all([entities["product"], entities["quantity"], entities["unit"]]):
        voice_listing.status = ListingStatus.CANCELLED
        db.commit()
        
        # Send error SMS
        await sms_service.send_sms(
            voice_listing.phone_number,
            "GramShree: Product details samajh nahi aayi. Kripya dobara try karen aur product name, quantity bolen."
        )
        return {"status": "failed", "reason": "incomplete_extraction"}
    
    # Get pricing suggestion
    pricing = pricing_service.suggest_price(
        product=entities["product"],
        quantity=entities["quantity"],
        location_landmark=entities["location_landmark"]
    )
    
    # Create product listing
    user = db.query(User).filter(User.id == voice_listing.user_id).first()
    
    # Update user location if not set
    if entities["location_landmark"] and not user.location_landmark:
        user.location_landmark = entities["location_landmark"]
    
    product_listing = ProductListing(
        voice_listing_id=voice_listing.id,
        seller_id=voice_listing.user_id,
        product_name=entities["product"],
        quantity=entities["quantity"],
        unit=entities["unit"],
        location_landmark=entities["location_landmark"] or user.location_landmark or "Unknown",
        ai_suggested_price=pricing["suggested_price_per_unit"],
        final_price=pricing["suggested_price_per_unit"],  # Auto-accept AI price
        status=ListingStatus.LIVE
    )
    
    db.add(product_listing)
    voice_listing.status = ListingStatus.LIVE
    db.commit()
    db.refresh(product_listing)
    
    # Send confirmation SMS
    await sms_service.send_listing_confirmation(
        to_phone=voice_listing.phone_number,
        product=entities["product"],
        quantity=entities["quantity"],
        unit=entities["unit"],
        price=pricing["suggested_price_per_unit"]
    )
    
    logger.info(f"Successfully created product listing: {product_listing.id}")
    
    return {
        "status": "success",
        "listing_id": product_listing.id,
        "product": entities["product"],
        "price": pricing["suggested_price_per_unit"]
    }


@router.post("/confirm_order/{code}")
async def confirm_order_by_code(code: str, request: Request, db: Session = Depends(get_db)):
    """
    Confirm order via missed call or SMS
    Matches confirmation code to pending order
    
    Args:
        code: 6-character confirmation code (e.g., A1B2C3)
    """
    from models import Order, OrderStatus
    
    # Get caller's phone from request (Twilio sends From parameter)
    # For webhook: await request.form()
    form_data = await request.form()
    caller_phone = form_data.get("From")
    
    if not caller_phone:
        raise HTTPException(status_code=400, detail="Caller phone not provided")
    
    # Find order with matching code
    order = db.query(Order).filter(
        Order.confirmation_code == code.upper(),
        Order.status == OrderStatus.AWAITING_CONFIRMATION
    ).first()
    
    if not order:
        return {"status": "error", "message": "Invalid code or order already confirmed"}
    
    # Verify the caller is the seller
    product = db.query(ProductListing).filter(ProductListing.id == order.product_listing_id).first()
    seller = db.query(User).filter(User.id == product.seller_id).first()
    
    if seller.phone != caller_phone:
        return {"status": "error", "message": "Phone number does not match seller"}
    
    # Confirm the order
    order.status = OrderStatus.CONFIRMED
    order.confirmed_at = datetime.utcnow()
    db.commit()
    
    # Send confirmation SMS to seller
    await sms_service.send_sms(
        seller.phone,
        f"GramShree: Order confirmed! Pickup scheduled hoga. Aapko SMS milega."
    )
    
    # Notify buyer
    buyer = db.query(User).filter(User.id == order.buyer_id).first()
    if buyer:
        await sms_service.send_sms(
            buyer.phone,
            f"GramShree: Your order for {product.product_name} confirmed by seller. Will be dispatched soon."
        )
    
    logger.info(f"Order {order.id} confirmed via code {code}")
    
    return {
        "status": "success",
        "order_id": order.id,
        "message": "Order confirmed successfully"
    }
