"""
IngredientSpy - Main FastAPI Application
Cosmetic Ingredient Analyzer for Indian Market
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from dotenv import load_dotenv

from app.database import get_db
from app.services.ocr_service import OCRService
from app.services.analysis_engine import AnalysisEngine
from app.services.ingredient_parser import IngredientParser
from app.services.caching_service import caching_service
from app.models.schemas import AnalysisRequest, AnalysisResponse, ImageAnalysisRequest
from app.core.config import settings

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="IngredientSpy API",
    description="Cosmetic Ingredient Analyzer for Indian Market",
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
analysis_engine = AnalysisEngine()
ingredient_parser = IngredientParser()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "IngredientSpy API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    # Check Redis health
    redis_health = caching_service.health_check()
    
    return {
        "status": "healthy",
        "database": "connected",  # TODO: Add actual DB health check
        "redis": redis_health["status"],
        "ocr": "available"        # TODO: Add actual OCR health check
    }

@app.post("/api/analyze/text", response_model=AnalysisResponse)
async def analyze_text(
    request: AnalysisRequest,
    db=Depends(get_db)
):
    """
    Analyze ingredient list from text input
    """
    try:
        # Parse and clean ingredient list
        ingredients = ingredient_parser.parse_ingredients(request.text)
        
        if not ingredients:
            raise HTTPException(
                status_code=400, 
                detail="No valid ingredients found in the provided text"
            )
        
        # Check cache first
        cached_result = caching_service.get_cached_analysis(ingredients, request.product_type)
        if cached_result:
            return AnalysisResponse(**cached_result)
        
        # Perform analysis
        analysis_result = await analysis_engine.analyze_ingredients(
            ingredients=ingredients,
            product_type=request.product_type,
            db=db
        )
        
        # Cache the result
        caching_service.cache_analysis_result(ingredients, request.product_type, analysis_result.dict())
        
        return analysis_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/api/analyze/image", response_model=AnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
    product_type: str = Form(...),
    db=Depends(get_db)
):
    """
    Analyze ingredient list from uploaded image
    """
    try:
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
        
        # Perform analysis
        analysis_result = await analysis_engine.analyze_ingredients(
            ingredients=ingredients,
            product_type=product_type,
            db=db
        )
        
        return analysis_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@app.get("/api/ingredients/search")
async def search_ingredients(
    query: str,
    limit: int = 10,
    db=Depends(get_db)
):
    """
    Search for ingredients in the database
    """
    try:
        # TODO: Implement ingredient search
        return {"ingredients": [], "query": query, "limit": limit}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
