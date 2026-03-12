"""
SMS Service for sending notifications via Twilio or MSG91
"""
import os
from twilio.rest import Client
import httpx
import logging

logger = logging.getLogger(__name__)


class SMSService:
    def __init__(self):
        self.provider = os.getenv("SMS_PROVIDER", "twilio")
        
        # Twilio config
        self.twilio_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.twilio_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.twilio_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        # MSG91 config
        self.msg91_key = os.getenv("MSG91_AUTH_KEY")
        self.msg91_sender = os.getenv("MSG91_SENDER_ID", "GRAMSH")
        
        # Initialize Twilio client if configured
        if self.twilio_sid and self.twilio_token:
            self.twilio_client = Client(self.twilio_sid, self.twilio_token)
        else:
            self.twilio_client = None
    
    async def send_sms(self, to_phone: str, message: str) -> bool:
        """
        Send SMS to the given phone number
        
        Args:
            to_phone: Recipient phone number (with country code)
            message: SMS content
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if self.provider == "twilio":
                return await self._send_twilio(to_phone, message)
            elif self.provider == "msg91":
                return await self._send_msg91(to_phone, message)
            else:
                # Mock mode for testing
                return self._mock_send(to_phone, message)
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
            return False
    
    async def _send_twilio(self, to_phone: str, message: str) -> bool:
        """Send SMS via Twilio"""
        if not self.twilio_client:
            logger.warning("Twilio not configured, using mock mode")
            return self._mock_send(to_phone, message)
        
        try:
            msg = self.twilio_client.messages.create(
                body=message,
                from_=self.twilio_number,
                to=to_phone
            )
            logger.info(f"Twilio SMS sent: {msg.sid}")
            return True
        except Exception as e:
            logger.error(f"Twilio error: {e}")
            return False
    
    async def _send_msg91(self, to_phone: str, message: str) -> bool:
        """Send SMS via MSG91"""
        if not self.msg91_key:
            logger.warning("MSG91 not configured, using mock mode")
            return self._mock_send(to_phone, message)
        
        url = "https://api.msg91.com/api/v5/flow/"
        
        # Remove + from phone number for MSG91
        clean_phone = to_phone.replace("+", "")
        
        payload = {
            "sender": self.msg91_sender,
            "mobiles": clean_phone,
            "message": message
        }
        
        headers = {
            "authkey": self.msg91_key,
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers, timeout=10)
                response.raise_for_status()
                logger.info(f"MSG91 SMS sent to {to_phone}")
                return True
        except Exception as e:
            logger.error(f"MSG91 error: {e}")
            return False
    
    def _mock_send(self, to_phone: str, message: str) -> bool:
        """Mock SMS sending for testing"""
        logger.info(f"[MOCK SMS] To: {to_phone}")
        logger.info(f"[MOCK SMS] Message: {message}")
        return True
    
    # Template methods for common messages
    async def send_listing_confirmation(self, to_phone: str, product: str, quantity: float, unit: str, price: float):
        """Send confirmation for new listing"""
        message = (
            f"GramShree: Aapki {product} ({quantity} {unit}) ki listing successful! "
            f"Suggested price: ₹{price}/{unit}. "
            f"Buyer se order aane par aapko SMS milega."
        )
        return await self.send_sms(to_phone, message)
    
    async def send_order_notification(self, to_phone: str, code: str, product: str, buyer_name: str):
        """Send order notification with confirmation code"""
        message = (
            f"GramShree: {buyer_name} ne aapki {product} order ki hai. "
            f"Confirm karne ke liye missed call dijiye: {code}. "
            f"Ya reply YES"
        )
        return await self.send_sms(to_phone, message)
    
    async def send_pickup_notification(self, to_phone: str, pickup_time: str, location: str):
        """Send pickup scheduling notification"""
        message = (
            f"GramShree: Aapke order ka pickup scheduled hai {pickup_time} ko. "
            f"Location: {location}. Driver aapko call karega."
        )
        return await self.send_sms(to_phone, message)


# Singleton instance
sms_service = SMSService()
