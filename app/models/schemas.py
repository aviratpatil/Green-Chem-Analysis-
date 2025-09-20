"""
Pydantic schemas for IngredientSpy API
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class ProductType(str, Enum):
    """Supported product types"""
    TOOTHPASTE = "toothpaste"
    SHAMPOO = "shampoo"
    SOAP = "soap"

class SafetyRating(str, Enum):
    """Safety rating levels"""
    SAFE = "safe"
    CAUTION = "caution"
    WARNING = "warning"
    DANGEROUS = "dangerous"
    UNKNOWN = "unknown"

class RegulatoryStatus(str, Enum):
    """Regulatory status for Indian market"""
    APPROVED = "approved"
    RESTRICTED = "restricted"
    BANNED = "banned"
    PENDING = "pending"
    UNKNOWN = "unknown"

class IngredientInfo(BaseModel):
    """Individual ingredient information"""
    name: str
    description: Optional[str] = None
    safety_rating: SafetyRating
    hazard_score: float = Field(ge=0, le=10, description="Hazard score from 0 (safe) to 10 (dangerous)")
    function: Optional[str] = None
    concentration_range: Optional[str] = None
    regulatory_status: RegulatoryStatus
    cdsco_status: Optional[str] = None
    bis_status: Optional[str] = None
    max_concentration_percentage: Optional[float] = None
    warnings: List[str] = []

class HazardAndComplianceReport(BaseModel):
    """Hazard and compliance analysis report"""
    overall_hazard_score: float = Field(ge=0, le=10)
    safety_level: SafetyRating
    compliance_status: str
    cdsco_violations: List[str] = []
    bis_violations: List[str] = []
    restricted_ingredients: List[str] = []
    banned_ingredients: List[str] = []
    concentration_warnings: List[str] = []
    recommendations: List[str] = []

class AnalysisSummary(BaseModel):
    """Analysis summary"""
    total_ingredients: int
    safe_ingredients: int
    caution_ingredients: int
    warning_ingredients: int
    dangerous_ingredients: int
    unknown_ingredients: int
    overall_safety_score: float
    regulatory_compliance: bool

class AnalysisRequest(BaseModel):
    """Request schema for text analysis"""
    text: str = Field(..., description="Ingredient list text")
    product_type: ProductType = Field(..., description="Type of cosmetic product")

class ImageAnalysisRequest(BaseModel):
    """Request schema for image analysis"""
    product_type: ProductType = Field(..., description="Type of cosmetic product")

class AnalysisResponse(BaseModel):
    """Response schema for analysis results"""
    success: bool = True
    product_type: ProductType
    summary: AnalysisSummary
    ingredients: List[IngredientInfo]
    hazard_and_compliance_report: HazardAndComplianceReport
    raw_text: Optional[str] = None
    processing_time_ms: Optional[float] = None
    analysis_timestamp: str

class IngredientSearchResult(BaseModel):
    """Ingredient search result"""
    name: str
    description: Optional[str] = None
    safety_rating: SafetyRating
    function: Optional[str] = None
    regulatory_status: RegulatoryStatus

class ErrorResponse(BaseModel):
    """Error response schema"""
    success: bool = False
    error: str
    details: Optional[Dict[str, Any]] = None
