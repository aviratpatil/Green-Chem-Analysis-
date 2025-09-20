"""
IngredientSpy - Simplified Main FastAPI Application (No Database/Redis)
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from dotenv import load_dotenv

from app.services.ocr_service import OCRService
from app.services.ingredient_parser import IngredientParser
from app.services.safety_scoring import SafetyScoringService
from app.services.regulatory_service import RegulatoryService
from app.models.schemas import AnalysisRequest, AnalysisResponse, ImageAnalysisRequest, AnalysisSummary, IngredientInfo, HazardAndComplianceReport, SafetyRating, RegulatoryStatus, ProductType
from app.core.config_simple import settings
import time
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="IngredientSpy API",
    description="Cosmetic Ingredient Analyzer for Indian Market (Simplified Mode)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ocr_service = OCRService()
ingredient_parser = IngredientParser()
safety_scoring = SafetyScoringService()
regulatory_service = RegulatoryService()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "IngredientSpy API is running (Simplified Mode)", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "mode": "simplified",
        "database": "not_required",
        "redis": "not_required",
        "ocr": "available"
    }

@app.post("/api/analyze/text", response_model=AnalysisResponse)
async def analyze_text(request: AnalysisRequest):
    """
    Analyze ingredient list from text input (Simplified Mode)
    """
    try:
        start_time = time.time()
        
        # Parse and clean ingredient list
        ingredients = ingredient_parser.parse_ingredients(request.text)
        
        if not ingredients:
            raise HTTPException(
                status_code=400, 
                detail="No valid ingredients found in the provided text"
            )
        
        # Perform simplified analysis
        analysis_result = await perform_simplified_analysis(ingredients, request.product_type)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Create response
        response = AnalysisResponse(
            success=True,
            product_type=request.product_type,
            summary=analysis_result['summary'],
            ingredients=analysis_result['ingredients'],
            hazard_and_compliance_report=analysis_result['hazard_report'],
            raw_text=request.text,
            processing_time_ms=processing_time,
            analysis_timestamp=datetime.utcnow().isoformat()
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/api/analyze/image", response_model=AnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
    product_type: str = Form(...)
):
    """
    Analyze ingredient list from uploaded image (Simplified Mode)
    """
    try:
        start_time = time.time()
        
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail="File must be an image"
            )
        
        # Read image data
        image_data = await file.read()
        
        # Extract text using OCR
        extracted_text = await ocr_service.extract_text_from_image(image_data)
        
        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the image"
            )
        
        # Parse ingredients
        ingredients = ingredient_parser.parse_ingredients(extracted_text)
        
        if not ingredients:
            raise HTTPException(
                status_code=400,
                detail="No valid ingredients found in the extracted text"
            )
        
        # Perform simplified analysis
        analysis_result = await perform_simplified_analysis(ingredients, ProductType(product_type))
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Create response
        response = AnalysisResponse(
            success=True,
            product_type=ProductType(product_type),
            summary=analysis_result['summary'],
            ingredients=analysis_result['ingredients'],
            hazard_and_compliance_report=analysis_result['hazard_report'],
            raw_text=extracted_text,
            processing_time_ms=processing_time,
            analysis_timestamp=datetime.utcnow().isoformat()
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@app.get("/api/ingredients/search")
async def search_ingredients(query: str, limit: int = 10):
    """
    Search for ingredients (Simplified Mode - returns sample data)
    """
    # Sample ingredient data for demonstration
    sample_ingredients = [
        {
            "name": "Water",
            "description": "Purified water used as a base in cosmetic formulations",
            "safety_rating": "safe",
            "function": "Solvent, Base"
        },
        {
            "name": "Sodium Lauryl Sulfate",
            "description": "Surfactant used for foaming and cleansing",
            "safety_rating": "warning",
            "function": "Surfactant, Foaming Agent"
        },
        {
            "name": "Glycerin",
            "description": "Humectant that helps retain moisture in skin and hair",
            "safety_rating": "safe",
            "function": "Humectant, Moisturizer"
        }
    ]
    
    # Filter by query
    filtered_ingredients = [
        ing for ing in sample_ingredients 
        if query.lower() in ing['name'].lower()
    ][:limit]
    
    return {"ingredients": filtered_ingredients, "query": query, "limit": limit}

async def perform_simplified_analysis(ingredients: list, product_type: ProductType) -> dict:
    """Perform simplified analysis without database"""
    
    # Analyze each ingredient
    ingredient_results = []
    total_hazard_score = 0
    
    for ingredient_name in ingredients:
        # Calculate safety score
        ingredient_data = {
            'name': ingredient_name,
            'description': None,
            'safety_rating': SafetyRating.UNKNOWN,
            'hazard_score': 5.0,
            'function': None,
            'concentration_range': None,
            'regulatory_status': RegulatoryStatus.UNKNOWN,
            'cdsco_status': None,
            'bis_status': None,
            'max_concentration_percentage': None,
            'warnings': []
        }
        
        # Calculate safety score
        safety_score = safety_scoring.calculate_safety_score(ingredient_data, product_type)
        safety_rating = safety_scoring._score_to_rating(safety_score)
        
        # Check regulatory status
        is_banned = regulatory_service.is_ingredient_banned(ingredient_name)
        is_restricted = regulatory_service.is_ingredient_restricted(ingredient_name)
        
        if is_banned:
            regulatory_status = RegulatoryStatus.BANNED
            safety_rating = SafetyRating.DANGEROUS
            safety_score = 10.0
        elif is_restricted:
            regulatory_status = RegulatoryStatus.RESTRICTED
        else:
            regulatory_status = RegulatoryStatus.APPROVED
        
        # Create ingredient info
        ingredient_info = IngredientInfo(
            name=ingredient_name,
            description=ingredient_data['description'],
            safety_rating=safety_rating,
            hazard_score=safety_score,
            function=ingredient_data['function'],
            concentration_range=ingredient_data['concentration_range'],
            regulatory_status=regulatory_status,
            cdsco_status=ingredient_data['cdsco_status'],
            bis_status=ingredient_data['bis_status'],
            max_concentration_percentage=ingredient_data['max_concentration_percentage'],
            warnings=ingredient_data['warnings']
        )
        
        ingredient_results.append(ingredient_info)
        total_hazard_score += safety_score
    
    # Calculate summary
    total_ingredients = len(ingredients)
    overall_safety_score = max(0, 10 - (total_hazard_score / total_ingredients)) if total_ingredients > 0 else 0
    
    # Count by safety rating
    safe_count = sum(1 for ing in ingredient_results if ing.safety_rating == SafetyRating.SAFE)
    caution_count = sum(1 for ing in ingredient_results if ing.safety_rating == SafetyRating.CAUTION)
    warning_count = sum(1 for ing in ingredient_results if ing.safety_rating == SafetyRating.WARNING)
    dangerous_count = sum(1 for ing in ingredient_results if ing.safety_rating == SafetyRating.DANGEROUS)
    unknown_count = sum(1 for ing in ingredient_results if ing.safety_rating == SafetyRating.UNKNOWN)
    
    # Check compliance
    banned_ingredients = [ing.name for ing in ingredient_results if ing.regulatory_status == RegulatoryStatus.BANNED]
    restricted_ingredients = [ing.name for ing in ingredient_results if ing.regulatory_status == RegulatoryStatus.RESTRICTED]
    regulatory_compliance = len(banned_ingredients) == 0
    
    summary = AnalysisSummary(
        total_ingredients=total_ingredients,
        safe_ingredients=safe_count,
        caution_ingredients=caution_count,
        warning_ingredients=warning_count,
        dangerous_ingredients=dangerous_count,
        unknown_ingredients=unknown_count,
        overall_safety_score=overall_safety_score,
        regulatory_compliance=regulatory_compliance
    )
    
    # Create hazard report
    overall_hazard_score = total_hazard_score / total_ingredients if total_ingredients > 0 else 0
    
    if overall_hazard_score <= 2.0:
        safety_level = SafetyRating.SAFE
    elif overall_hazard_score <= 4.0:
        safety_level = SafetyRating.CAUTION
    elif overall_hazard_score <= 6.0:
        safety_level = SafetyRating.WARNING
    else:
        safety_level = SafetyRating.DANGEROUS
    
    compliance_status = "Compliant" if regulatory_compliance else "Non-compliant"
    
    recommendations = []
    if banned_ingredients:
        recommendations.append("Remove banned ingredients to ensure regulatory compliance")
    if restricted_ingredients:
        recommendations.append("Verify concentration limits for restricted ingredients")
    if not recommendations:
        recommendations.append("Product appears to be safe and compliant with Indian regulations")
    
    hazard_report = HazardAndComplianceReport(
        overall_hazard_score=overall_hazard_score,
        safety_level=safety_level,
        compliance_status=compliance_status,
        cdsco_violations=[],
        bis_violations=[],
        restricted_ingredients=restricted_ingredients,
        banned_ingredients=banned_ingredients,
        concentration_warnings=[],
        recommendations=recommendations
    )
    
    return {
        'summary': summary,
        'ingredients': ingredient_results,
        'hazard_report': hazard_report
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main_simple:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
