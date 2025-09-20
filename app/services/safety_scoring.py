"""
Safety Scoring Service for ingredient hazard assessment
"""

from typing import Dict, Any, List
from app.models.schemas import ProductType, SafetyRating
import logging

logger = logging.getLogger(__name__)

class SafetyScoringService:
    """Service for calculating ingredient safety scores"""
    
    def __init__(self):
        """Initialize safety scoring service"""
        # Known hazardous ingredients with their base hazard scores
        self.hazardous_ingredients = {
            # High hazard (8-10)
            'sodium lauryl sulfate': 8.5,
            'sodium laureth sulfate': 8.0,
            'triclosan': 9.0,
            'formaldehyde': 10.0,
            'parabens': 7.5,
            'phthalates': 8.0,
            'sulfates': 8.0,
            
            # Medium-high hazard (6-8)
            'cocamidopropyl betaine': 6.5,
            'sodium chloride': 6.0,
            'alcohol': 7.0,
            'fragrance': 6.5,
            'artificial colors': 6.0,
            'synthetic preservatives': 7.0,
            
            # Medium hazard (4-6)
            'titanium dioxide': 4.5,
            'zinc oxide': 4.0,
            'glycerin': 3.0,
            'coconut oil': 2.0,
            'shea butter': 2.0,
            'aloe vera': 2.0,
            
            # Low hazard (0-4)
            'water': 0.0,
            'natural oils': 1.0,
            'plant extracts': 1.5,
            'vitamins': 2.0,
            'minerals': 2.5,
        }
        
        # Product-specific safety considerations
        self.product_safety_factors = {
            ProductType.TOOTHPASTE: {
                'fluoride_ingredients': 3.0,  # Fluoride is generally safe in toothpaste
                'abrasive_ingredients': 4.0,  # Abrasives can be harsh
                'whitening_agents': 5.0,  # Whitening agents can be harsh
            },
            ProductType.SHAMPOO: {
                'sulfate_ingredients': 8.0,  # Sulfates are harsh for hair
                'silicone_ingredients': 6.0,  # Silicones can build up
                'protein_ingredients': 2.0,  # Proteins are generally safe
            },
            ProductType.SOAP: {
                'alkaline_ingredients': 6.0,  # High pH can be harsh
                'synthetic_detergents': 7.0,  # Synthetic detergents can be harsh
                'natural_ingredients': 2.0,  # Natural ingredients are generally safe
            }
        }
    
    def calculate_safety_score(self, ingredient_data: Dict[str, Any], product_type: ProductType) -> float:
        """
        Calculate safety score for an ingredient
        
        Args:
            ingredient_data: Ingredient information
            product_type: Type of cosmetic product
            
        Returns:
            Safety score from 0 (safe) to 10 (dangerous)
        """
        try:
            ingredient_name = ingredient_data['name'].lower()
            base_score = 5.0  # Default moderate score
            
            # Check against known hazardous ingredients
            base_score = self._get_base_hazard_score(ingredient_name)
            
            # Apply product-specific adjustments
            adjusted_score = self._apply_product_specific_adjustments(
                base_score, ingredient_name, product_type
            )
            
            # Apply regulatory status adjustments
            final_score = self._apply_regulatory_adjustments(
                adjusted_score, ingredient_data
            )
            
            # Ensure score is within bounds
            final_score = max(0.0, min(10.0, final_score))
            
            return round(final_score, 2)
            
        except Exception as e:
            logger.error(f"Safety scoring failed for {ingredient_data.get('name', 'unknown')}: {str(e)}")
            return 5.0  # Default moderate score on error
    
    def _get_base_hazard_score(self, ingredient_name: str) -> float:
        """Get base hazard score for an ingredient"""
        # Direct match
        if ingredient_name in self.hazardous_ingredients:
            return self.hazardous_ingredients[ingredient_name]
        
        # Partial match for ingredient families
        for family, score in self.hazardous_ingredients.items():
            if family in ingredient_name or ingredient_name in family:
                return score
        
        # Check for common hazardous patterns
        if any(pattern in ingredient_name for pattern in ['sulfate', 'sulfonate']):
            return 8.0
        elif any(pattern in ingredient_name for pattern in ['paraben', 'methyl', 'propyl', 'butyl']):
            return 7.5
        elif any(pattern in ingredient_name for pattern in ['alcohol', 'ethanol', 'isopropanol']):
            return 7.0
        elif any(pattern in ingredient_name for pattern in ['fragrance', 'parfum', 'aroma']):
            return 6.5
        elif any(pattern in ingredient_name for pattern in ['color', 'dye', 'pigment']):
            return 6.0
        elif any(pattern in ingredient_name for pattern in ['preservative', 'antimicrobial']):
            return 6.5
        elif any(pattern in ingredient_name for pattern in ['oil', 'butter', 'extract']):
            return 2.0
        elif any(pattern in ingredient_name for pattern in ['water', 'aqua']):
            return 0.0
        
        # Default moderate score for unknown ingredients
        return 5.0
    
    def _apply_product_specific_adjustments(
        self, 
        base_score: float, 
        ingredient_name: str, 
        product_type: ProductType
    ) -> float:
        """Apply product-specific safety adjustments"""
        if product_type not in self.product_safety_factors:
            return base_score
        
        factors = self.product_safety_factors[product_type]
        adjusted_score = base_score
        
        # Apply product-specific adjustments
        for category, adjustment in factors.items():
            if self._ingredient_matches_category(ingredient_name, category):
                adjusted_score = (base_score + adjustment) / 2  # Average with adjustment
        
        return adjusted_score
    
    def _ingredient_matches_category(self, ingredient_name: str, category: str) -> bool:
        """Check if ingredient matches a safety category"""
        category_patterns = {
            'fluoride_ingredients': ['fluoride', 'fluor', 'f'],
            'abrasive_ingredients': ['silica', 'calcium', 'baking soda', 'sodium bicarbonate'],
            'whitening_agents': ['peroxide', 'bleach', 'whitening', 'brightening'],
            'sulfate_ingredients': ['sulfate', 'sulfonate', 'sles', 'sls'],
            'silicone_ingredients': ['silicone', 'dimethicone', 'cyclomethicone'],
            'protein_ingredients': ['protein', 'keratin', 'collagen', 'amino'],
            'alkaline_ingredients': ['sodium hydroxide', 'potassium hydroxide', 'lye'],
            'synthetic_detergents': ['detergent', 'surfactant', 'foaming'],
            'natural_ingredients': ['natural', 'organic', 'plant', 'herbal', 'botanical']
        }
        
        patterns = category_patterns.get(category, [])
        return any(pattern in ingredient_name.lower() for pattern in patterns)
    
    def _apply_regulatory_adjustments(self, base_score: float, ingredient_data: Dict[str, Any]) -> float:
        """Apply regulatory status adjustments to safety score"""
        adjusted_score = base_score
        
        # Increase score for banned ingredients
        if ingredient_data.get('regulatory_status') == 'banned':
            adjusted_score = min(10.0, base_score + 3.0)
        
        # Increase score for restricted ingredients
        elif ingredient_data.get('regulatory_status') == 'restricted':
            adjusted_score = min(10.0, base_score + 1.5)
        
        # Decrease score for approved ingredients
        elif ingredient_data.get('regulatory_status') == 'approved':
            adjusted_score = max(0.0, base_score - 1.0)
        
        # Apply concentration-based adjustments
        max_concentration = ingredient_data.get('max_concentration_percentage')
        if max_concentration is not None:
            if max_concentration < 1.0:  # Very low concentration limit
                adjusted_score = min(10.0, base_score + 2.0)
            elif max_concentration < 5.0:  # Low concentration limit
                adjusted_score = min(10.0, base_score + 1.0)
        
        return adjusted_score
    
    def get_safety_recommendations(self, ingredient_name: str, safety_score: float) -> List[str]:
        """Get safety recommendations for an ingredient"""
        recommendations = []
        
        if safety_score >= 8.0:
            recommendations.append(f"Consider avoiding {ingredient_name} - high hazard potential")
        elif safety_score >= 6.0:
            recommendations.append(f"Use {ingredient_name} with caution - moderate hazard potential")
        elif safety_score >= 4.0:
            recommendations.append(f"{ingredient_name} is generally safe but monitor for reactions")
        else:
            recommendations.append(f"{ingredient_name} is considered safe for use")
        
        return recommendations
    
    def get_ingredient_safety_summary(self, ingredient_name: str, safety_score: float) -> Dict[str, Any]:
        """Get comprehensive safety summary for an ingredient"""
        return {
            'name': ingredient_name,
            'safety_score': safety_score,
            'safety_rating': self._score_to_rating(safety_score),
            'recommendations': self.get_safety_recommendations(ingredient_name, safety_score),
            'hazard_level': self._get_hazard_level(safety_score)
        }
    
    def _score_to_rating(self, score: float) -> SafetyRating:
        """Convert safety score to safety rating"""
        if score <= 2.0:
            return SafetyRating.SAFE
        elif score <= 4.0:
            return SafetyRating.CAUTION
        elif score <= 6.0:
            return SafetyRating.WARNING
        elif score <= 8.0:
            return SafetyRating.DANGEROUS
        else:
            return SafetyRating.DANGEROUS
    
    def _get_hazard_level(self, score: float) -> str:
        """Get human-readable hazard level"""
        if score <= 2.0:
            return "Very Low"
        elif score <= 4.0:
            return "Low"
        elif score <= 6.0:
            return "Moderate"
        elif score <= 8.0:
            return "High"
        else:
            return "Very High"
