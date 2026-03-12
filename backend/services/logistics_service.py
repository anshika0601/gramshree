"""
Logistics clustering and route optimization service
Groups pickups by location and creates optimized routes for drivers
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
import math
import qrcode
import io
import base64
import secrets
import logging

logger = logging.getLogger(__name__)


@dataclass
class PickupPoint:
    id: int
    landmark: str
    latitude: Optional[float]
    longitude: Optional[float]
    quantity: float


class LogisticsService:
    def __init__(self):
        # Maximum pickups per driver route
        self.max_pickups_per_route = 8
        # Maximum distance for clustering (km)
        self.cluster_radius_km = 10
    
    def cluster_pickups(self, pickups: List[PickupPoint]) -> Dict[str, List[PickupPoint]]:
        """
        Group pickups into clusters for efficient routing
        
        Args:
            pickups: List of pickup points with locations
        
        Returns:
            Dict mapping cluster_id to list of pickup points
        """
        if not pickups:
            return {}
        
        clusters = {}
        unclustered = pickups.copy()
        cluster_id = 0
        
        while unclustered:
            # Start new cluster with first unclustered point
            seed = unclustered.pop(0)
            current_cluster = [seed]
            cluster_key = f"cluster_{cluster_id}"
            
            # Find nearby points
            to_remove = []
            for pickup in unclustered[:]:
                if len(current_cluster) >= self.max_pickups_per_route:
                    break
                
                # Check if within cluster radius
                if self._is_nearby(seed, pickup):
                    current_cluster.append(pickup)
                    to_remove.append(pickup)
            
            # Remove clustered points
            for point in to_remove:
                unclustered.remove(point)
            
            clusters[cluster_key] = current_cluster
            cluster_id += 1
        
        logger.info(f"Created {len(clusters)} clusters from {len(pickups)} pickups")
        return clusters
    
    def optimize_route(self, pickups: List[PickupPoint]) -> List[PickupPoint]:
        """
        Optimize pickup sequence using nearest neighbor algorithm
        (Simplified - production would use better algorithms like OR-Tools)
        
        Args:
            pickups: List of pickup points in a cluster
        
        Returns:
            Ordered list of pickups for optimal route
        """
        if len(pickups) <= 1:
            return pickups
        
        # Start with first pickup
        route = [pickups[0]]
        remaining = pickups[1:]
        
        # Greedy nearest neighbor
        while remaining:
            current = route[-1]
            
            # Find nearest remaining pickup
            nearest = min(
                remaining, 
                key=lambda p: self._distance(current, p)
            )
            
            route.append(nearest)
            remaining.remove(nearest)
        
        logger.info(f"Optimized route with {len(route)} stops")
        return route
    
    def generate_qr_code(self, order_id: int) -> str:
        """
        Generate QR code for pickup verification
        
        Args:
            order_id: Order ID to encode
        
        Returns:
            Base64 encoded QR code image
        """
        # Create unique code
        code = f"GRAMSHREE-{order_id}-{secrets.token_hex(4).upper()}"
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(code)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return code  # Return code string for database storage
    
    def _is_nearby(self, point1: PickupPoint, point2: PickupPoint) -> bool:
        """Check if two points are within cluster radius"""
        # If no coordinates, use landmark matching
        if not all([point1.latitude, point1.longitude, point2.latitude, point2.longitude]):
            # Simple landmark matching
            return self._landmarks_similar(point1.landmark, point2.landmark)
        
        distance = self._distance(point1, point2)
        return distance <= self.cluster_radius_km
    
    def _distance(self, point1: PickupPoint, point2: PickupPoint) -> float:
        """
        Calculate distance between two points in km
        Uses Haversine formula if coordinates available, else estimated
        """
        if not all([point1.latitude, point1.longitude, point2.latitude, point2.longitude]):
            # If no coordinates, return 0 if landmarks match, else large distance
            return 0 if self._landmarks_similar(point1.landmark, point2.landmark) else 999
        
        # Haversine formula
        lat1, lon1 = math.radians(point1.latitude), math.radians(point1.longitude)
        lat2, lon2 = math.radians(point2.latitude), math.radians(point2.longitude)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth radius in km
        r = 6371
        
        return c * r
    
    def _landmarks_similar(self, landmark1: str, landmark2: str) -> bool:
        """Check if two landmarks are similar (simple keyword matching)"""
        l1 = landmark1.lower()
        l2 = landmark2.lower()
        
        # Extract common keywords
        keywords1 = set(l1.split())
        keywords2 = set(l2.split())
        
        # Check for common words
        common = keywords1 & keywords2
        
        # Similar if at least 2 words match
        return len(common) >= 2


# Singleton instance
logistics_service = LogisticsService()
