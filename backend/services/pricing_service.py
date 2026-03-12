"""
AI Pricing Engine for GramShree
Suggests fair market prices based on product, quantity, location, and season
"""
from typing import Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class PricingService:
    def __init__(self):
        # Base prices (₹ per kg/liter/dozen) - Sample data
        self.base_prices = {
            # Pulses
            "Gahat Dal": 85,
            "Rajma": 120,
            "Masoor Dal": 95,
            "Chana Dal": 80,
            "Toor Dal": 110,
            "Urad Dal": 100,
            "Moong Dal": 105,
            
            # Grains
            "Wheat": 25,
            "Rice": 40,
            "Bajra": 30,
            "Jowar": 28,
            "Corn": 22,
            
            # Dairy (per liter/kg)
            "Milk": 50,
            "Ghee": 450,
            "Curd": 45,
            "Paneer": 280,
            
            # Others
            "Eggs": 60,  # per dozen
            "Honey": 350,  # per kg
            "Vegetables": 30,  # avg per kg
            "Fruits": 40  # avg per kg
        }
        
        # Location premium/discount (%)
        self.location_factors = {
            "urban": 1.15,  # 15% premium in cities
            "semi-urban": 1.05,  # 5% premium
            "rural": 1.0,  # Base price
            "remote": 0.95  # 5% discount for very remote areas
        }
        
        # Seasonal factors (month-based)
        self.seasonal_factors = {
            # Example: Pulses cheaper during harvest season (Oct-Dec)
            "pulses_harvest": {
                "months": [10, 11, 12],
                "factor": 0.92
            },
            # Grains cheaper during Rabi harvest (Mar-Apr)
            "grains_harvest": {
                "months": [3, 4],
                "factor": 0.90
            }
        }
    
    def suggest_price(
        self, 
        product: str, 
        quantity: float, 
        location_landmark: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Calculate AI-suggested price for a product
        
        Args:
            product: Product name (e.g., "Gahat Dal")
            quantity: Quantity in standard units
            location_landmark: Location description
        
        Returns:
            Dict with suggested_price_per_unit, total_price, base_price, adjustments
        """
        # Get base price
        base_price = self.base_prices.get(product, 50)  # Default ₹50 if unknown
        
        # Calculate adjustments
        location_factor = self._get_location_factor(location_landmark)
        seasonal_factor = self._get_seasonal_factor(product)
        volume_discount = self._get_volume_discount(quantity)
        
        # Calculate final price per unit
        adjusted_price = base_price * location_factor * seasonal_factor * volume_discount
        
        # Round to nearest rupee
        price_per_unit = round(adjusted_price, 2)
        total_price = round(price_per_unit * quantity, 2)
        
        result = {
            "suggested_price_per_unit": price_per_unit,
            "total_price": total_price,
            "base_price": base_price,
            "adjustments": {
                "location_factor": location_factor,
                "seasonal_factor": seasonal_factor,
                "volume_discount": volume_discount
            }
        }
        
        logger.info(f"Pricing for {product}: {result}")
        return result
    
    def _get_location_factor(self, location: Optional[str]) -> float:
        """Determine location premium/discount"""
        if not location:
            return 1.0  # No adjustment if location unknown
        
        location_lower = location.lower()
        
        # Simple keyword matching
        if any(word in location_lower for word in ["city", "शहर", "market", "बाजार"]):
            return self.location_factors["urban"]
        elif any(word in location_lower for word in ["town", "कस्बा"]):
            return self.location_factors["semi-urban"]
        elif any(word in location_lower for word in ["remote", "दूर", "पहाड़"]):
            return self.location_factors["remote"]
        
        return self.location_factors["rural"]  # Default to rural
    
    def _get_seasonal_factor(self, product: str) -> float:
        """Calculate seasonal price adjustment"""
        current_month = datetime.now().month
        
        # Check if product is a pulse
        if "dal" in product.lower() or product in ["Rajma", "Chana"]:
            if current_month in self.seasonal_factors["pulses_harvest"]["months"]:
                return self.seasonal_factors["pulses_harvest"]["factor"]
        
        # Check if product is a grain
        if product in ["Wheat", "Rice", "Bajra", "Jowar", "Corn"]:
            if current_month in self.seasonal_factors["grains_harvest"]["months"]:
                return self.seasonal_factors["grains_harvest"]["factor"]
        
        return 1.0  # No seasonal adjustment
    
    def _get_volume_discount(self, quantity: float) -> float:
        """Calculate bulk purchase discount"""
        if quantity >= 100:  # 100+ kg
            return 0.95  # 5% discount
        elif quantity >= 50:  # 50-99 kg
            return 0.97  # 3% discount
        elif quantity >= 20:  # 20-49 kg
            return 0.99  # 1% discount
        
        return 1.0  # No discount for small quantities
    
    async def fetch_agmarknet_price(self, product: str, state: str) -> Optional[float]:
        """
        Fetch real-time price from Agmarknet API
        This is a placeholder - real implementation would call actual Agmarknet API
        
        API: https://agmarknet.gov.in/
        """
        # TODO: Implement actual Agmarknet API integration
        # For now, return None (will use base prices)
        logger.info(f"Agmarknet API not yet implemented for {product} in {state}")
        return None


# Singleton instance
pricing_service = PricingService()
