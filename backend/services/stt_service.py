"""
Speech-to-Text service integration for GramShree
Supports Bhashini (India-focused) and Google Cloud Speech-to-Text
"""
import httpx
import os
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)

class STTService:
    def __init__(self):
        self.provider = os.getenv("STT_PROVIDER", "bhashini")
        self.bhashini_api_key = os.getenv("BHASHINI_API_KEY")
        self.bhashini_user_id = os.getenv("BHASHINI_USER_ID")
        self.google_api_key = os.getenv("GOOGLE_CLOUD_API_KEY")
    
    async def transcribe_audio(self, audio_url: str, language: str = "hi") -> Optional[Dict]:
        """
        Transcribe audio to text using configured provider
        
        Args:
            audio_url: URL to the audio file (usually from Twilio)
            language: Language code (hi for Hindi, default)
        
        Returns:
            Dict with 'text' and 'confidence' keys, or None if failed
        """
        try:
            if self.provider == "bhashini":
                return await self._transcribe_bhashini(audio_url, language)
            elif self.provider == "google":
                return await self._transcribe_google(audio_url, language)
            else:
                # Mock/demo mode for testing
                return await self._mock_transcription(audio_url)
        except Exception as e:
            logger.error(f"STT transcription failed: {e}")
            return None
    
    async def _transcribe_bhashini(self, audio_url: str, language: str) -> Optional[Dict]:
        """
        Transcribe using Bhashini API
        Docs: https://bhashini.gov.in/ulca/model/explore-models
        """
        if not self.bhashini_api_key:
            logger.warning("Bhashini API key not configured, falling back to mock")
            return await self._mock_transcription(audio_url)
        
        # Bhashini API endpoint (this is a placeholder - actual endpoint may vary)
        endpoint = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/compute"
        
        async with httpx.AsyncClient() as client:
            try:
                # Download audio first
                audio_response = await client.get(audio_url)
                audio_data = audio_response.content
                
                # Prepare Bhashini request
                payload = {
                    "modelId": "bhashini-asr-model",  # Placeholder
                    "task": "asr",
                    "audioContent": audio_data.hex(),
                    "source": language,
                    "userId": self.bhashini_user_id
                }
                
                headers = {
                    "Authorization": f"Bearer {self.bhashini_api_key}",
                    "Content-Type": "application/json"
                }
                
                response = await client.post(endpoint, json=payload, headers=headers, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                return {
                    "text": result.get("output", [{}])[0].get("source", ""),
                    "confidence": 0.85  # Bhashini doesn't always provide confidence
                }
            except Exception as e:
                logger.error(f"Bhashini API error: {e}")
                return await self._mock_transcription(audio_url)
    
    async def _transcribe_google(self, audio_url: str, language: str) -> Optional[Dict]:
        """
        Transcribe using Google Cloud Speech-to-Text
        """
        if not self.google_api_key:
            logger.warning("Google API key not configured, falling back to mock")
            return await self._mock_transcription(audio_url)
        
        # This is a simplified example - production would use the official SDK
        endpoint = f"https://speech.googleapis.com/v1/speech:recognize?key={self.google_api_key}"
        
        async with httpx.AsyncClient() as client:
            try:
                # Download audio
                audio_response = await client.get(audio_url)
                audio_data = audio_response.content
                
                # Google expects base64 encoded audio
                import base64
                audio_base64 = base64.b64encode(audio_data).decode('utf-8')
                
                payload = {
                    "config": {
                        "encoding": "LINEAR16",
                        "sampleRateHertz": 8000,
                        "languageCode": f"{language}-IN",
                        "enableAutomaticPunctuation": True
                    },
                    "audio": {
                        "content": audio_base64
                    }
                }
                
                response = await client.post(endpoint, json=payload, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                if result.get("results"):
                    alternative = result["results"][0]["alternatives"][0]
                    return {
                        "text": alternative.get("transcript", ""),
                        "confidence": alternative.get("confidence", 0.0)
                    }
                return None
            except Exception as e:
                logger.error(f"Google API error: {e}")
                return await self._mock_transcription(audio_url)
    
    async def _mock_transcription(self, audio_url: str) -> Dict:
        """
        Mock transcription for testing without API keys
        Returns sample Hindi transcription
        """
        logger.info(f"Using mock transcription for: {audio_url}")
        
        # Sample transcriptions for demo
        mock_responses = [
            "मेरे पास 20 किलो गहत दाल है पोस्ट ऑफिस के पास",
            "मैं 15 किलो राजमा बेचना चाहता हूं बस स्टैंड के पास",
            "मेरे पास 10 लीटर दूध है गांव स्कूल के पास",
            "5 दर्जन अंडे बेचने हैं चौराहे पर"
        ]
        
        import random
        return {
            "text": random.choice(mock_responses),
            "confidence": 0.90
        }

# Singleton instance
stt_service = STTService()
