"""
NLP Service for extracting entities from Hindi/regional language text
Extracts: product name, quantity, unit, location landmark
"""
import re
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class NLPService:
    def __init__(self):
        # Common agricultural products and their variations
        self.product_dictionary = {
            # Pulses (दाल)
            "गहत": "Gahat Dal",
            "गहत दाल": "Gahat Dal",
            "राजमा": "Rajma",
            "मसूर": "Masoor Dal",
            "मसूर दाल": "Masoor Dal",
            "चना": "Chana",
            "चना दाल": "Chana Dal",
            "तुअर": "Toor Dal",
            "तुअर दाल": "Toor Dal",
            "उड़द": "Urad Dal",
            "उड़द दाल": "Urad Dal",
            "मूंग": "Moong Dal",
            "मूंग दाल": "Moong Dal",
            
            # Grains (अनाज)
            "गेहूं": "Wheat",
            "चावल": "Rice",
            "बाजरा": "Bajra",
            "ज्वार": "Jowar",
            "मक्का": "Corn",
            
            # Dairy
            "दूध": "Milk",
            "घी": "Ghee",
            "दही": "Curd",
            "पनीर": "Paneer",
            
            # Others
            "अंडे": "Eggs",
            "अंडा": "Eggs",
            "शहद": "Honey",
            "सब्जी": "Vegetables",
            "फल": "Fruits"
        }
        
        # Units and their standardized forms
        self.unit_patterns = {
            r"\b(\d+)\s*(?:किलो|kg|kilo|किलोग्राम)\b": ("kg", 1),
            r"\b(\d+)\s*(?:ग्राम|gram|gm)\b": ("kg", 0.001),
            r"\b(\d+)\s*(?:लीटर|litre|liter|l)\b": ("liter", 1),
            r"\b(\d+)\s*(?:दर्जन|dozen)\b": ("dozen", 1),
            r"\b(\d+)\s*(?:बोरी|बोरा|bag|sack)\b": ("bag", 1),
            r"\b(\d+)\s*(?:quintals?|क्विंटल)\b": ("kg", 100),
        }
        
        # Location markers
        self.location_keywords = [
            "पास", "के पास", "near", "नजदीक",
            "पोस्ट ऑफिस", "post office",
            "बस स्टैंड", "bus stand",
            "स्कूल", "school",
            "मंदिर", "temple", "mandir",
            "बाजार", "market", "मार्केट",
            "चौराहा", "chowk", "crossing",
            "गांव", "village", "gaon"
        ]
    
    def extract_entities(self, text: str) -> Dict[str, Optional[str]]:
        """
        Extract product, quantity, unit, and location from Hindi/regional text
        
        Args:
            text: Transcribed text from voice input
        
        Returns:
            Dict with keys: product, quantity, unit, location_landmark
        """
        text_lower = text.lower()
        
        product = self._extract_product(text_lower)
        quantity, unit = self._extract_quantity_and_unit(text_lower)
        location = self._extract_location(text_lower)
        
        result = {
            "product": product,
            "quantity": quantity,
            "unit": unit,
            "location_landmark": location,
            "original_text": text
        }
        
        logger.info(f"Extracted entities: {result}")
        return result
    
    def _extract_product(self, text: str) -> Optional[str]:
        """Extract product name from text"""
        for keyword, product_name in self.product_dictionary.items():
            if keyword in text:
                return product_name
        
        # If no match found, try to extract noun phrase (simplified)
        # Look for patterns like "X बेचना", "X है", "मेरे पास X"
        patterns = [
            r"मेरे पास ([^\s]+(?:\s+[^\s]+)?)",
            r"(\w+)\s+(?:बेचना|बेचने|है)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                candidate = match.group(1).strip()
                # Return if it's not a common word
                if candidate not in ["है", "में", "से", "को"]:
                    return candidate.title()
        
        return None
    
    def _extract_quantity_and_unit(self, text: str) -> tuple[Optional[float], Optional[str]]:
        """Extract quantity and standardized unit"""
        for pattern, (unit, multiplier) in self.unit_patterns.items():
            match = re.search(pattern, text)
            if match:
                try:
                    quantity = float(match.group(1)) * multiplier
                    return quantity, unit
                except ValueError:
                    continue
        
        # Try to extract just a number if no unit found
        number_match = re.search(r"\b(\d+(?:\.\d+)?)\b", text)
        if number_match:
            try:
                quantity = float(number_match.group(1))
                return quantity, "kg"  # Default unit
            except ValueError:
                pass
        
        return None, None
    
    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location landmark from text"""
        # Look for location keywords and extract surrounding context
        for keyword in self.location_keywords:
            if keyword in text:
                # Find position of keyword
                idx = text.find(keyword)
                
                # Extract 3-5 words around the keyword
                words = text.split()
                keyword_words = keyword.split()
                
                # Find keyword position in words
                for i, word in enumerate(words):
                    if keyword_words[0] in word:
                        # Extract context (2 words before, keyword, 2 words after)
                        start = max(0, i - 2)
                        end = min(len(words), i + len(keyword_words) + 2)
                        location_phrase = " ".join(words[start:end])
                        return location_phrase.strip()
        
        # If no landmark found, look for phrases with "में" or "पर"
        location_patterns = [
            r"(?:में|पर)\s+([^,\.]+)",
            r"([^,\.]+)\s+(?:में|पर)"
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return None


# Singleton instance
nlp_service = NLPService()
