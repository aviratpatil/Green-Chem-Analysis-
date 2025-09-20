"""
Analysis Engine for ingredient safety and regulatory compliance
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.schemas import (
    AnalysisResponse, AnalysisSummary, IngredientInfo, 
    HazardAndComplianceReport, SafetyRating, RegulatoryStatus,
    ProductType
)
from app.models.database import Ingredient, RegulatoryStandard
from app.services.regulatory_service import RegulatoryService
from app.services.safety_scoring import SafetyScoringService
import logging
from datetime import datetime
import time

logger = logging.getLogger(__name__)

class AnalysisEngine:
    """Core analysis engine for ingredient evaluation"""
    
    def __init__(self):
        """Initialize analysis engine"""
        self.regulatory_service = RegulatoryService()
        self.safety_scoring = SafetyScoringService()
    
    async def analyze_ingredients(
        self, 
        ingredients: List[str], 
        product_type: ProductType,
        db: Session
    ) -> AnalysisResponse:
        """
        Analyze a list of ingredients for safety and compliance
        
        Args:
            ingredients: List of ingredient names
            product_type: Type of cosmetic product
            db: Database session
            
        Returns:
            Complete analysis response
        """
        start_time = time.time()
        
        try:
            # Get ingredient data from database
            ingredient_data = await self._get_ingredient_data(ingredients, db)
            
            # Perform safety analysis
            safety_analysis = await self._analyze_safety(ingredient_data, product_type)
            
            # Perform regulatory compliance analysis
            compliance_analysis = await self._analyze_compliance(ingredient_data, product_type, db)
            
            # Generate summary
            summary = self._generate_summary(safety_analysis, compliance_analysis)
            
            # Generate hazard and compliance report
            hazard_report = self._generate_hazard_report(safety_analysis, compliance_analysis)
            
            # Calculate processing time
            processing_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            # Create response
            response = AnalysisResponse(
                success=True,
                product_type=product_type,
                summary=summary,
                ingredients=safety_analysis,
                hazard_and_compliance_report=hazard_report,
                processing_time_ms=processing_time,
                analysis_timestamp=datetime.utcnow().isoformat()
            )
            
            logger.info(f"Analysis completed in {processing_time:.2f}ms for {len(ingredients)} ingredients")
            return response
            
        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}")
            raise Exception(f"Analysis failed: {str(e)}")
    
    async def _get_ingredient_data(self, ingredients: List[str], db: Session) -> List[Dict[str, Any]]:
        """Get ingredient data from database"""
        ingredient_data = []
        
        for ingredient_name in ingredients:
            # Query database for ingredient
            db_ingredient = db.query(Ingredient).filter(
                Ingredient.name.ilike(f"%{ingredient_name}%")
            ).first()
            
            if db_ingredient:
                ingredient_data.append({
                    'name': db_ingredient.name,
                    'description': db_ingredient.description,
                    'safety_rating': db_ingredient.safety_rating,
                    'hazard_score': db_ingredient.hazard_score,
                    'function': db_ingredient.function,
                    'concentration_range': db_ingredient.concentration_range,
                    'regulatory_status': db_ingredient.regulatory_status,
                    'cdsco_status': db_ingredient.cdsco_status,
                    'bis_status': db_ingredient.bis_status,
                    'max_concentration_percentage': db_ingredient.max_concentration_percentage,
                    'warnings': db_ingredient.warnings.split(',') if db_ingredient.warnings else []
                })
            else:
                # Create unknown ingredient entry
                ingredient_data.append({
                    'name': ingredient_name,
                    'description': None,
                    'safety_rating': SafetyRating.UNKNOWN,
                    'hazard_score': 5.0,  # Default moderate hazard score
                    'function': None,
                    'concentration_range': None,
                    'regulatory_status': RegulatoryStatus.UNKNOWN,
                    'cdsco_status': None,
                    'bis_status': None,
                    'max_concentration_percentage': None,
                    'warnings': ['Ingredient not found in database']
                })
        
        return ingredient_data
    
    async def _analyze_safety(self, ingredient_data: List[Dict[str, Any]], product_type: ProductType) -> List[IngredientInfo]:
        """Analyze safety of ingredients"""
        safety_results = []
        
        for data in ingredient_data:
            # Calculate safety score
            safety_score = self.safety_scoring.calculate_safety_score(data, product_type)
            
            # Determine safety rating
            safety_rating = self._determine_safety_rating(safety_score)
            
            # Create ingredient info
            ingredient_info = IngredientInfo(
                name=data['name'],
                description=data['description'],
                safety_rating=safety_rating,
                hazard_score=safety_score,
                function=data['function'],
                concentration_range=data['concentration_range'],
                regulatory_status=data['regulatory_status'],
                cdsco_status=data['cdsco_status'],
                bis_status=data['bis_status'],
                max_concentration_percentage=data['max_concentration_percentage'],
                warnings=data['warnings']
            )
            
            safety_results.append(ingredient_info)
        
        return safety_results
    
    async def _analyze_compliance(self, ingredient_data: List[Dict[str, Any]], product_type: ProductType, db: Session) -> Dict[str, Any]:
        """Analyze regulatory compliance"""
        compliance_results = {
            'cdsco_violations': [],
            'bis_violations': [],
            'restricted_ingredients': [],
            'banned_ingredients': [],
            'concentration_warnings': []
        }
        
        for data in ingredient_data:
            # Check CDSCO compliance
            cdsco_check = await self.regulatory_service.check_cdsco_compliance(data, product_type, db)
            if cdsco_check['violations']:
                compliance_results['cdsco_violations'].extend(cdsco_check['violations'])
            
            # Check BIS compliance
            bis_check = await self.regulatory_service.check_bis_compliance(data, product_type, db)
            if bis_check['violations']:
                compliance_results['bis_violations'].extend(bis_check['violations'])
            
            # Check for restricted/banned ingredients
            if data['regulatory_status'] == RegulatoryStatus.RESTRICTED:
                compliance_results['restricted_ingredients'].append(data['name'])
            elif data['regulatory_status'] == RegulatoryStatus.BANNED:
                compliance_results['banned_ingredients'].append(data['name'])
            
            # Check concentration limits
            if data['max_concentration_percentage']:
                # This would need actual concentration data from the product
                # For now, we'll flag ingredients that have concentration limits
                compliance_results['concentration_warnings'].append(
                    f"{data['name']} has concentration limit: {data['max_concentration_percentage']}%"
                )
        
        return compliance_results
    
    def _determine_safety_rating(self, hazard_score: float) -> SafetyRating:
        """Determine safety rating based on hazard score"""
        if hazard_score <= 2.0:
            return SafetyRating.SAFE
        elif hazard_score <= 4.0:
            return SafetyRating.CAUTION
        elif hazard_score <= 6.0:
            return SafetyRating.WARNING
        elif hazard_score <= 8.0:
            return SafetyRating.DANGEROUS
        else:
            return SafetyRating.DANGEROUS
    
    def _generate_summary(self, safety_analysis: List[IngredientInfo], compliance_analysis: Dict[str, Any]) -> AnalysisSummary:
        """Generate analysis summary"""
        total_ingredients = len(safety_analysis)
        
        # Count by safety rating
        safe_count = sum(1 for ing in safety_analysis if ing.safety_rating == SafetyRating.SAFE)
        caution_count = sum(1 for ing in safety_analysis if ing.safety_rating == SafetyRating.CAUTION)
        warning_count = sum(1 for ing in safety_analysis if ing.safety_rating == SafetyRating.WARNING)
        dangerous_count = sum(1 for ing in safety_analysis if ing.safety_rating == SafetyRating.DANGEROUS)
        unknown_count = sum(1 for ing in safety_analysis if ing.safety_rating == SafetyRating.UNKNOWN)
        
        # Calculate overall safety score
        if total_ingredients > 0:
            total_hazard_score = sum(ing.hazard_score for ing in safety_analysis)
            overall_safety_score = max(0, 10 - (total_hazard_score / total_ingredients))
        else:
            overall_safety_score = 0.0
        
        # Check regulatory compliance
        regulatory_compliance = (
            len(compliance_analysis['cdsco_violations']) == 0 and
            len(compliance_analysis['bis_violations']) == 0 and
            len(compliance_analysis['banned_ingredients']) == 0
        )
        
        return AnalysisSummary(
            total_ingredients=total_ingredients,
            safe_ingredients=safe_count,
            caution_ingredients=caution_count,
            warning_ingredients=warning_count,
            dangerous_ingredients=dangerous_count,
            unknown_ingredients=unknown_count,
            overall_safety_score=overall_safety_score,
            regulatory_compliance=regulatory_compliance
        )
    
    def _generate_hazard_report(self, safety_analysis: List[IngredientInfo], compliance_analysis: Dict[str, Any]) -> HazardAndComplianceReport:
        """Generate hazard and compliance report"""
        # Calculate overall hazard score
        if safety_analysis:
            total_hazard_score = sum(ing.hazard_score for ing in safety_analysis)
            overall_hazard_score = total_hazard_score / len(safety_analysis)
        else:
            overall_hazard_score = 0.0
        
        # Determine safety level
        if overall_hazard_score <= 2.0:
            safety_level = SafetyRating.SAFE
        elif overall_hazard_score <= 4.0:
            safety_level = SafetyRating.CAUTION
        elif overall_hazard_score <= 6.0:
            safety_level = SafetyRating.WARNING
        else:
            safety_level = SafetyRating.DANGEROUS
        
        # Determine compliance status
        has_violations = (
            compliance_analysis['cdsco_violations'] or
            compliance_analysis['bis_violations'] or
            compliance_analysis['banned_ingredients']
        )
        
        compliance_status = "Compliant" if not has_violations else "Non-compliant"
        
        # Generate recommendations
        recommendations = self._generate_recommendations(safety_analysis, compliance_analysis)
        
        return HazardAndComplianceReport(
            overall_hazard_score=overall_hazard_score,
            safety_level=safety_level,
            compliance_status=compliance_status,
            cdsco_violations=compliance_analysis['cdsco_violations'],
            bis_violations=compliance_analysis['bis_violations'],
            restricted_ingredients=compliance_analysis['restricted_ingredients'],
            banned_ingredients=compliance_analysis['banned_ingredients'],
            concentration_warnings=compliance_analysis['concentration_warnings'],
            recommendations=recommendations
        )
    
    def _generate_recommendations(self, safety_analysis: List[IngredientInfo], compliance_analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Safety recommendations
        dangerous_ingredients = [ing for ing in safety_analysis if ing.safety_rating == SafetyRating.DANGEROUS]
        if dangerous_ingredients:
            recommendations.append(f"Consider avoiding products with {len(dangerous_ingredients)} dangerous ingredients")
        
        # Compliance recommendations
        if compliance_analysis['banned_ingredients']:
            recommendations.append("Remove banned ingredients to ensure regulatory compliance")
        
        if compliance_analysis['restricted_ingredients']:
            recommendations.append("Verify concentration limits for restricted ingredients")
        
        if compliance_analysis['cdsco_violations']:
            recommendations.append("Address CDSCO compliance violations")
        
        if compliance_analysis['bis_violations']:
            recommendations.append("Address BIS compliance violations")
        
        # General recommendations
        if not recommendations:
            recommendations.append("Product appears to be safe and compliant with Indian regulations")
        
        return recommendations
