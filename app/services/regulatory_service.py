"""
Regulatory Service for CDSCO and BIS compliance checking
"""

from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from app.models.database import RegulatoryStandard, Ingredient
from app.models.schemas import ProductType, RegulatoryStatus
import logging

logger = logging.getLogger(__name__)

class RegulatoryService:
    """Service for regulatory compliance checking"""
    
    def __init__(self):
        """Initialize regulatory service"""
        # CDSCO banned ingredients for cosmetics (Indian market)
        self.cdsco_banned_ingredients = {
            'mercury', 'lead', 'arsenic', 'cadmium', 'chromium', 'nickel',
            'formaldehyde', 'hydroquinone', 'chloroform', 'carbon tetrachloride',
            'benzene', 'toluene', 'xylene', 'phenol', 'cresol', 'resorcinol',
            'salicylic acid', 'sodium hydroxide', 'potassium hydroxide',
            'ammonium hydroxide', 'calcium hydroxide', 'magnesium hydroxide'
        }
        
        # CDSCO restricted ingredients with concentration limits
        self.cdsco_restricted_ingredients = {
            'sodium lauryl sulfate': 5.0,  # 5% max
            'sodium laureth sulfate': 5.0,  # 5% max
            'cocamidopropyl betaine': 10.0,  # 10% max
            'triclosan': 0.3,  # 0.3% max
            'benzyl alcohol': 1.0,  # 1% max
            'phenoxyethanol': 1.0,  # 1% max
            'methylparaben': 0.4,  # 0.4% max
            'propylparaben': 0.4,  # 0.4% max
            'butylparaben': 0.4,  # 0.4% max
            'ethylparaben': 0.4,  # 0.4% max
            'sodium fluoride': 0.15,  # 0.15% max for toothpaste
            'stannous fluoride': 0.4,  # 0.4% max for toothpaste
            'titanium dioxide': 25.0,  # 25% max
            'zinc oxide': 25.0,  # 25% max
        }
        
        # BIS standards for cosmetics
        self.bis_standards = {
            'toothpaste': {
                'fluoride_content_max': 0.15,  # 0.15% max fluoride
                'abrasive_ph_max': 10.5,  # pH should not exceed 10.5
                'heavy_metals_max': 0.001,  # 1 ppm max for heavy metals
            },
            'shampoo': {
                'ph_range': (4.0, 8.0),  # pH should be between 4.0 and 8.0
                'foam_volume_min': 100,  # Minimum foam volume
                'viscosity_min': 1000,  # Minimum viscosity in cP
            },
            'soap': {
                'total_fatty_matter_min': 76.0,  # Minimum 76% TFM
                'ph_range': (9.0, 10.5),  # pH should be between 9.0 and 10.5
                'moisture_max': 13.0,  # Maximum 13% moisture
            }
        }
    
    async def check_cdsco_compliance(
        self, 
        ingredient_data: Dict[str, Any], 
        product_type: ProductType, 
        db: Session
    ) -> Dict[str, Any]:
        """
        Check CDSCO compliance for an ingredient
        
        Args:
            ingredient_data: Ingredient information
            product_type: Type of cosmetic product
            db: Database session
            
        Returns:
            Compliance check results
        """
        violations = []
        ingredient_name = ingredient_data['name'].lower()
        
        try:
            # Check if ingredient is banned
            if ingredient_name in self.cdsco_banned_ingredients:
                violations.append(f"{ingredient_data['name']} is banned by CDSCO for cosmetic use")
            
            # Check if ingredient is restricted
            if ingredient_name in self.cdsco_restricted_ingredients:
                max_concentration = self.cdsco_restricted_ingredients[ingredient_name]
                violations.append(
                    f"{ingredient_data['name']} is restricted by CDSCO to maximum {max_concentration}%"
                )
            
            # Check database for additional restrictions
            db_restrictions = db.query(RegulatoryStandard).filter(
                RegulatoryStandard.standard_type == 'CDSCO',
                RegulatoryStandard.ingredient_name.ilike(f"%{ingredient_name}%")
            ).all()
            
            for restriction in db_restrictions:
                if restriction.status == RegulatoryStatus.BANNED:
                    violations.append(f"{ingredient_data['name']} is banned by CDSCO: {restriction.restrictions}")
                elif restriction.status == RegulatoryStatus.RESTRICTED:
                    violations.append(f"{ingredient_data['name']} is restricted by CDSCO: {restriction.restrictions}")
            
            return {
                'compliant': len(violations) == 0,
                'violations': violations,
                'standard': 'CDSCO'
            }
            
        except Exception as e:
            logger.error(f"CDSCO compliance check failed for {ingredient_name}: {str(e)}")
            return {
                'compliant': False,
                'violations': [f"CDSCO compliance check failed: {str(e)}"],
                'standard': 'CDSCO'
            }
    
    async def check_bis_compliance(
        self, 
        ingredient_data: Dict[str, Any], 
        product_type: ProductType, 
        db: Session
    ) -> Dict[str, Any]:
        """
        Check BIS compliance for an ingredient
        
        Args:
            ingredient_data: Ingredient information
            product_type: Type of cosmetic product
            db: Database session
            
        Returns:
            Compliance check results
        """
        violations = []
        ingredient_name = ingredient_data['name'].lower()
        
        try:
            # Check BIS standards for the product type
            if product_type.value in self.bis_standards:
                standards = self.bis_standards[product_type.value]
                
                # Check specific ingredient restrictions
                if ingredient_name == 'sodium fluoride' and product_type == ProductType.TOOTHPASTE:
                    if 'fluoride_content_max' in standards:
                        max_fluoride = standards['fluoride_content_max']
                        violations.append(f"Fluoride content should not exceed {max_fluoride}% as per BIS standards")
                
                # Check pH requirements
                if 'ph_range' in standards:
                    ph_min, ph_max = standards['ph_range']
                    violations.append(f"Product pH should be between {ph_min} and {ph_max} as per BIS standards")
            
            # Check database for BIS restrictions
            db_restrictions = db.query(RegulatoryStandard).filter(
                RegulatoryStandard.standard_type == 'BIS',
                RegulatoryStandard.ingredient_name.ilike(f"%{ingredient_name}%")
            ).all()
            
            for restriction in db_restrictions:
                if restriction.status == RegulatoryStatus.BANNED:
                    violations.append(f"{ingredient_data['name']} is banned by BIS: {restriction.restrictions}")
                elif restriction.status == RegulatoryStatus.RESTRICTED:
                    violations.append(f"{ingredient_data['name']} is restricted by BIS: {restriction.restrictions}")
            
            return {
                'compliant': len(violations) == 0,
                'violations': violations,
                'standard': 'BIS'
            }
            
        except Exception as e:
            logger.error(f"BIS compliance check failed for {ingredient_name}: {str(e)}")
            return {
                'compliant': False,
                'violations': [f"BIS compliance check failed: {str(e)}"],
                'standard': 'BIS'
            }
    
    async def check_concentration_limits(
        self, 
        ingredient_data: Dict[str, Any], 
        product_type: ProductType
    ) -> Dict[str, Any]:
        """
        Check concentration limits for ingredients
        
        Args:
            ingredient_data: Ingredient information
            product_type: Type of cosmetic product
            
        Returns:
            Concentration check results
        """
        violations = []
        ingredient_name = ingredient_data['name'].lower()
        
        try:
            # Check CDSCO concentration limits
            if ingredient_name in self.cdsco_restricted_ingredients:
                max_concentration = self.cdsco_restricted_ingredients[ingredient_name]
                violations.append(f"{ingredient_data['name']} concentration should not exceed {max_concentration}%")
            
            # Check product-specific limits
            if product_type == ProductType.TOOTHPASTE:
                if ingredient_name in ['sodium fluoride', 'stannous fluoride']:
                    violations.append("Fluoride content should be within safe limits for toothpaste")
            
            return {
                'compliant': len(violations) == 0,
                'violations': violations
            }
            
        except Exception as e:
            logger.error(f"Concentration check failed for {ingredient_name}: {str(e)}")
            return {
                'compliant': False,
                'violations': [f"Concentration check failed: {str(e)}"]
            }
    
    def get_regulatory_standards(self, product_type: ProductType) -> Dict[str, Any]:
        """
        Get regulatory standards for a product type
        
        Args:
            product_type: Type of cosmetic product
            
        Returns:
            Regulatory standards dictionary
        """
        return self.bis_standards.get(product_type.value, {})
    
    def is_ingredient_banned(self, ingredient_name: str) -> bool:
        """
        Check if an ingredient is banned
        
        Args:
            ingredient_name: Name of the ingredient
            
        Returns:
            True if banned, False otherwise
        """
        return ingredient_name.lower() in self.cdsco_banned_ingredients
    
    def is_ingredient_restricted(self, ingredient_name: str) -> bool:
        """
        Check if an ingredient is restricted
        
        Args:
            ingredient_name: Name of the ingredient
            
        Returns:
            True if restricted, False otherwise
        """
        return ingredient_name.lower() in self.cdsco_restricted_ingredients
    
    def get_max_concentration(self, ingredient_name: str) -> Optional[float]:
        """
        Get maximum allowed concentration for an ingredient
        
        Args:
            ingredient_name: Name of the ingredient
            
        Returns:
            Maximum concentration percentage or None
        """
        return self.cdsco_restricted_ingredients.get(ingredient_name.lower())
