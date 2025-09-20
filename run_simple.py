"""
Simple standalone IngredientSpy application
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import time
from datetime import datetime
from typing import List, Dict, Any
import re

# Simple enums
class SafetyRating:
    SAFE = "safe"
    CAUTION = "caution"
    WARNING = "warning"
    DANGEROUS = "dangerous"
    UNKNOWN = "unknown"

class RegulatoryStatus:
    APPROVED = "approved"
    RESTRICTED = "restricted"
    BANNED = "banned"
    PENDING = "pending"
    UNKNOWN = "unknown"

class ProductType:
    TOOTHPASTE = "toothpaste"
    SHAMPOO = "shampoo"
    SOAP = "soap"

# Initialize FastAPI app
app = FastAPI(
    title="IngredientSpy API",
    description="Cosmetic Ingredient Analyzer for Indian Market (Simplified Mode)",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Comprehensive toothpaste ingredient database
INGREDIENT_DATA = {
    # Base Ingredients - Safe
    'water': {'safety': SafetyRating.SAFE, 'hazard': 0.0, 'function': 'Solvent, Base'},
    'aqua': {'safety': SafetyRating.SAFE, 'hazard': 0.0, 'function': 'Solvent, Base'},
    'glycerin': {'safety': SafetyRating.SAFE, 'hazard': 1.0, 'function': 'Humectant, Moisturizer'},
    'glycerol': {'safety': SafetyRating.SAFE, 'hazard': 1.0, 'function': 'Humectant, Moisturizer'},
    'sorbitol': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Humectant, Sweetener'},
    'xylitol': {'safety': SafetyRating.SAFE, 'hazard': 1.0, 'function': 'Sweetener, Anti-cavity'},
    'erythritol': {'safety': SafetyRating.SAFE, 'hazard': 1.0, 'function': 'Sweetener'},
    'mannitol': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Sweetener, Humectant'},
    
    # Fluoride Compounds - Caution to Safe
    'sodium fluoride': {'safety': SafetyRating.CAUTION, 'hazard': 3.0, 'function': 'Cavity Prevention, Remineralization'},
    'stannous fluoride': {'safety': SafetyRating.CAUTION, 'hazard': 3.5, 'function': 'Cavity Prevention, Anti-bacterial'},
    'sodium monofluorophosphate': {'safety': SafetyRating.CAUTION, 'hazard': 3.0, 'function': 'Cavity Prevention'},
    'amine fluoride': {'safety': SafetyRating.CAUTION, 'hazard': 3.5, 'function': 'Cavity Prevention'},
    
    # Abrasives - Safe to Caution
    'calcium carbonate': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Abrasive, Whitening'},
    'silica': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Abrasive, Whitening'},
    'hydrated silica': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Abrasive, Whitening'},
    'sodium bicarbonate': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Abrasive, Whitening, Deodorizing'},
    'baking soda': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Abrasive, Whitening, Deodorizing'},
    'dicalcium phosphate': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Abrasive'},
    'aluminum hydroxide': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Abrasive'},
    'zirconium silicate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Abrasive'},
    'titanium dioxide': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Whitening, Opacifier'},
    
    # Surfactants - Warning to Caution
    'sodium lauryl sulfate': {'safety': SafetyRating.WARNING, 'hazard': 6.5, 'function': 'Surfactant, Foaming Agent'},
    'sodium laureth sulfate': {'safety': SafetyRating.WARNING, 'hazard': 6.0, 'function': 'Surfactant, Foaming Agent'},
    'cocamidopropyl betaine': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Surfactant, Foaming Agent'},
    'sodium coco sulfate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Surfactant, Foaming Agent'},
    'sodium lauroamphoacetate': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Surfactant, Foaming Agent'},
    'cocamidopropyl hydroxysultaine': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Surfactant, Foaming Agent'},
    'sodium lauryl sarcosinate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Surfactant, Foaming Agent'},
    
    # Thickeners and Binders - Safe
    'carboxymethylcellulose': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Thickener, Binder'},
    'sodium carboxymethylcellulose': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Thickener, Binder'},
    'carrageenan': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Thickener, Binder'},
    'xanthan gum': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Thickener, Binder'},
    'guar gum': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Thickener, Binder'},
    'sodium alginate': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Thickener, Binder'},
    'hydroxyethylcellulose': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Thickener, Binder'},
    'methylcellulose': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Thickener, Binder'},
    
    # Preservatives - Warning to Caution
    'methylparaben': {'safety': SafetyRating.WARNING, 'hazard': 6.0, 'function': 'Preservative'},
    'propylparaben': {'safety': SafetyRating.WARNING, 'hazard': 6.5, 'function': 'Preservative'},
    'butylparaben': {'safety': SafetyRating.WARNING, 'hazard': 6.5, 'function': 'Preservative'},
    'ethylparaben': {'safety': SafetyRating.WARNING, 'hazard': 6.0, 'function': 'Preservative'},
    'phenoxyethanol': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Preservative'},
    'benzyl alcohol': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Preservative'},
    'sodium benzoate': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Preservative'},
    'potassium sorbate': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Preservative'},
    'triclosan': {'safety': SafetyRating.WARNING, 'hazard': 7.0, 'function': 'Antimicrobial, Preservative'},
    'chlorhexidine': {'safety': SafetyRating.CAUTION, 'hazard': 5.0, 'function': 'Antimicrobial, Preservative'},
    
    # Flavoring Agents - Safe to Warning
    'peppermint oil': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Flavoring, Antimicrobial'},
    'spearmint oil': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Flavoring, Antimicrobial'},
    'menthol': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Flavoring, Cooling Agent'},
    'eugenol': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Flavoring, Antimicrobial'},
    'thymol': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Flavoring, Antimicrobial'},
    'cinnamon oil': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Flavoring, Antimicrobial'},
    'clove oil': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Flavoring, Antimicrobial'},
    'fragrance': {'safety': SafetyRating.WARNING, 'hazard': 6.0, 'function': 'Fragrance'},
    'parfum': {'safety': SafetyRating.WARNING, 'hazard': 6.0, 'function': 'Fragrance'},
    'aroma': {'safety': SafetyRating.WARNING, 'hazard': 6.0, 'function': 'Fragrance'},
    'vanilla extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Flavoring'},
    'saccharin': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Sweetener'},
    'sodium saccharin': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Sweetener'},
    'aspartame': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Sweetener'},
    'acesulfame potassium': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Sweetener'},
    'sucralose': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Sweetener'},
    
    # Natural Extracts - Safe
    'neem extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Antimicrobial, Anti-inflammatory'},
    'tulsi extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Antimicrobial, Anti-inflammatory'},
    'aloe vera extract': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Soothing, Anti-inflammatory'},
    'chamomile extract': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Soothing, Anti-inflammatory'},
    'green tea extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Antioxidant, Antimicrobial'},
    'turmeric extract': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Anti-inflammatory, Antimicrobial'},
    'ginger extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Anti-inflammatory, Antimicrobial'},
    'clove extract': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Antimicrobial, Flavoring'},
    'cinnamon extract': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Antimicrobial, Flavoring'},
    'cardamom extract': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Flavoring, Antimicrobial'},
    'fennel extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Flavoring, Antimicrobial'},
    'licorice extract': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Anti-inflammatory, Flavoring'},
    'mint extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Flavoring, Antimicrobial'},
    'basil extract': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Antimicrobial, Flavoring'},
    'oregano extract': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Antimicrobial, Flavoring'},
    
    # Whitening Agents - Caution to Warning
    'hydrogen peroxide': {'safety': SafetyRating.WARNING, 'hazard': 7.0, 'function': 'Whitening, Antimicrobial'},
    'carbamide peroxide': {'safety': SafetyRating.WARNING, 'hazard': 6.5, 'function': 'Whitening'},
    'sodium percarbonate': {'safety': SafetyRating.WARNING, 'hazard': 6.5, 'function': 'Whitening'},
    'papain': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Whitening, Enzyme'},
    'bromelain': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Whitening, Enzyme'},
    'activated charcoal': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Whitening, Absorbent'},
    'bamboo charcoal': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Whitening, Absorbent'},
    'silica gel': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Whitening, Absorbent'},
    
    # pH Adjusters - Safe to Caution
    'sodium hydroxide': {'safety': SafetyRating.CAUTION, 'hazard': 6.0, 'function': 'pH Adjuster'},
    'potassium hydroxide': {'safety': SafetyRating.CAUTION, 'hazard': 6.0, 'function': 'pH Adjuster'},
    'citric acid': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'pH Adjuster, Chelating Agent'},
    'sodium citrate': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'pH Adjuster, Chelating Agent'},
    'trisodium phosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'pH Adjuster'},
    'sodium phosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'pH Adjuster'},
    'monosodium phosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'pH Adjuster'},
    
    # Chelating Agents - Safe
    'edta': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Chelating Agent'},
    'disodium edta': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Chelating Agent'},
    'tetrasodium edta': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Chelating Agent'},
    'sodium gluconate': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Chelating Agent'},
    'sodium phytate': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Chelating Agent'},
    
    # Anti-tartar Agents - Caution
    'pyrophosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Anti-tartar'},
    'tetrasodium pyrophosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Anti-tartar'},
    'tetrapotassium pyrophosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Anti-tartar'},
    'sodium tripolyphosphate': {'safety': SafetyRating.CAUTION, 'hazard': 4.5, 'function': 'Anti-tartar'},
    'zinc citrate': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Anti-tartar, Antimicrobial'},
    'zinc lactate': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Anti-tartar, Antimicrobial'},
    'zinc oxide': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Anti-tartar, Antimicrobial'},
    
    # Desensitizing Agents - Safe to Caution
    'potassium nitrate': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Desensitizing'},
    'strontium chloride': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Desensitizing'},
    'strontium acetate': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Desensitizing'},
    'arginine': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Desensitizing'},
    'calcium sodium phosphosilicate': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Desensitizing'},
    
    # Colorants - Safe to Warning
    'fd&c blue no. 1': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Colorant'},
    'fd&c blue no. 2': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Colorant'},
    'fd&c green no. 3': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Colorant'},
    'fd&c red no. 40': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Colorant'},
    'fd&c yellow no. 5': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Colorant'},
    'fd&c yellow no. 6': {'safety': SafetyRating.CAUTION, 'hazard': 4.0, 'function': 'Colorant'},
    'titanium dioxide': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Whitening, Opacifier'},
    'iron oxide': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Colorant'},
    'caramel': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Colorant'},
    
    # Vitamins and Minerals - Safe
    'vitamin e': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Antioxidant'},
    'tocopherol': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Antioxidant'},
    'ascorbic acid': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Antioxidant'},
    'calcium': {'safety': SafetyRating.SAFE, 'hazard': 1.5, 'function': 'Mineral, Remineralization'},
    'phosphorus': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Mineral, Remineralization'},
    'magnesium': {'safety': SafetyRating.SAFE, 'hazard': 2.0, 'function': 'Mineral, Remineralization'},
    'zinc': {'safety': SafetyRating.SAFE, 'hazard': 2.5, 'function': 'Mineral, Antimicrobial'},
    
    # Banned/Dangerous Ingredients
    'formaldehyde': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Carcinogenic'},
    'lead': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Neurotoxic'},
    'mercury': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Highly Toxic'},
    'arsenic': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Highly Toxic'},
    'cadmium': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Carcinogenic'},
    'chromium': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Carcinogenic'},
    'nickel': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Allergenic'},
    'hydroquinone': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Carcinogenic'},
    'chloroform': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Carcinogenic'},
    'carbon tetrachloride': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Carcinogenic'},
    'benzene': {'safety': SafetyRating.DANGEROUS, 'hazard': 10.0, 'function': 'Banned - Carcinogenic'},
    'toluene': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Neurotoxic'},
    'xylene': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Neurotoxic'},
    'phenol': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Toxic'},
    'cresol': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Toxic'},
    'resorcinol': {'safety': SafetyRating.DANGEROUS, 'hazard': 9.0, 'function': 'Banned - Toxic'},
    'salicylic acid': {'safety': SafetyRating.DANGEROUS, 'hazard': 8.0, 'function': 'Banned - Toxic'},
    'ammonium hydroxide': {'safety': SafetyRating.DANGEROUS, 'hazard': 8.0, 'function': 'Banned - Corrosive'},
    'calcium hydroxide': {'safety': SafetyRating.DANGEROUS, 'hazard': 8.0, 'function': 'Banned - Corrosive'},
    'magnesium hydroxide': {'safety': SafetyRating.DANGEROUS, 'hazard': 8.0, 'function': 'Banned - Corrosive'},
}

# Pre-computed analysis results for popular toothpaste products
TOOTHPASTE_ANALYSIS_CACHE = {
    'colgate total advanced whitening': {
        "success": True,
        "product_info": {
            "name": "Colgate Total Advanced Whitening",
            "brand": "Colgate",
            "description": "Advanced whitening toothpaste with fluoride protection",
            "category": "Whitening",
            "price_range": "₹80-120"
        },
        "summary": {
            "total_ingredients": 13,
            "safe_ingredients": 9,
            "caution_ingredients": 2,
            "warning_ingredients": 2,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 7.27,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "sodium fluoride", "safety_rating": "caution", "hazard_score": 4.0, "function": "Anti-cavity, Remineralization", "regulatory_status": "approved", "warnings": ["Keep out of reach of children"]},
            {"name": "xylitol", "safety_rating": "safe", "hazard_score": 1.0, "function": "Sweetener, Anti-cavity", "regulatory_status": "approved", "warnings": []},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "triclosan", "safety_rating": "warning", "hazard_score": 6.0, "function": "Antimicrobial, Antibacterial", "regulatory_status": "restricted", "warnings": ["May contribute to antibiotic resistance", "Environmental concerns"]}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.73,
            "safety_level": "caution",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": ["triclosan"],
            "recommendations": ["Consider triclosan-free alternatives for environmental safety"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Triclosan",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    },
    'colgate total 12': {
        "success": True,
        "product_info": {
            "name": "Colgate Total 12",
            "brand": "Colgate",
            "description": "12-hour protection against bacteria",
            "category": "Antibacterial",
            "price_range": "₹90-130"
        },
        "summary": {
            "total_ingredients": 14,
            "safe_ingredients": 9,
            "caution_ingredients": 3,
            "warning_ingredients": 2,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 7.18,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "sodium fluoride", "safety_rating": "caution", "hazard_score": 4.0, "function": "Anti-cavity, Remineralization", "regulatory_status": "approved", "warnings": ["Keep out of reach of children"]},
            {"name": "xylitol", "safety_rating": "safe", "hazard_score": 1.0, "function": "Sweetener, Anti-cavity", "regulatory_status": "approved", "warnings": []},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "triclosan", "safety_rating": "warning", "hazard_score": 6.0, "function": "Antimicrobial, Antibacterial", "regulatory_status": "restricted", "warnings": ["May contribute to antibiotic resistance", "Environmental concerns"]},
            {"name": "zinc citrate", "safety_rating": "safe", "hazard_score": 2.5, "function": "Antimicrobial, Anti-tartar", "regulatory_status": "approved", "warnings": []}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.82,
            "safety_level": "caution",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": ["triclosan"],
            "recommendations": ["Consider triclosan-free alternatives for environmental safety"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Triclosan, Zinc Citrate",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    },
    'patanjali dant kanti': {
        "success": True,
        "product_info": {
            "name": "Patanjali Dant Kanti",
            "brand": "Patanjali",
            "description": "Ayurvedic toothpaste with neem and clove",
            "category": "Ayurvedic",
            "price_range": "₹60-90"
        },
        "summary": {
            "total_ingredients": 14,
            "safe_ingredients": 12,
            "caution_ingredients": 2,
            "warning_ingredients": 0,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 8.5,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "neem extract", "safety_rating": "safe", "hazard_score": 1.5, "function": "Antimicrobial, Anti-inflammatory", "regulatory_status": "approved", "warnings": []},
            {"name": "tulsi extract", "safety_rating": "safe", "hazard_score": 1.0, "function": "Antimicrobial, Antioxidant", "regulatory_status": "approved", "warnings": []},
            {"name": "clove oil", "safety_rating": "caution", "hazard_score": 4.0, "function": "Antimicrobial, Analgesic", "regulatory_status": "approved", "warnings": ["May cause allergic reactions in some individuals"]},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "turmeric extract", "safety_rating": "safe", "hazard_score": 1.5, "function": "Anti-inflammatory, Antioxidant", "regulatory_status": "approved", "warnings": []}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.14,
            "safety_level": "safe",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": [],
            "recommendations": ["Excellent choice for natural oral care", "Suitable for daily use"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    },
    'sensodyne repair and protect': {
        "success": True,
        "product_info": {
            "name": "Sensodyne Repair and Protect",
            "brand": "Sensodyne",
            "description": "Repair and protect sensitive teeth",
            "category": "Sensitive",
            "price_range": "₹120-180"
        },
        "summary": {
            "total_ingredients": 13,
            "safe_ingredients": 10,
            "caution_ingredients": 2,
            "warning_ingredients": 1,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 7.8,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "sodium fluoride", "safety_rating": "caution", "hazard_score": 4.0, "function": "Anti-cavity, Remineralization", "regulatory_status": "approved", "warnings": ["Keep out of reach of children"]},
            {"name": "potassium nitrate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Desensitizing Agent", "regulatory_status": "approved", "warnings": []},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "strontium acetate", "safety_rating": "safe", "hazard_score": 2.5, "function": "Desensitizing Agent", "regulatory_status": "approved", "warnings": []}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.2,
            "safety_level": "safe",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": [],
            "recommendations": ["Excellent for sensitive teeth", "Contains proven desensitizing agents"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Strontium Acetate",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    },
    'pepsodent complete care': {
        "success": True,
        "product_info": {
            "name": "Pepsodent Complete Care",
            "brand": "Pepsodent",
            "description": "Complete oral care protection",
            "category": "Complete Care",
            "price_range": "₹75-115"
        },
        "summary": {
            "total_ingredients": 13,
            "safe_ingredients": 9,
            "caution_ingredients": 2,
            "warning_ingredients": 2,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 7.4,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "sodium fluoride", "safety_rating": "caution", "hazard_score": 4.0, "function": "Anti-cavity, Remineralization", "regulatory_status": "approved", "warnings": ["Keep out of reach of children"]},
            {"name": "xylitol", "safety_rating": "safe", "hazard_score": 1.0, "function": "Sweetener, Anti-cavity", "regulatory_status": "approved", "warnings": []},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "zinc citrate", "safety_rating": "safe", "hazard_score": 2.5, "function": "Antimicrobial, Anti-tartar", "regulatory_status": "approved", "warnings": []}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.6,
            "safety_level": "caution",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": [],
            "recommendations": ["Good overall safety profile", "Suitable for daily use"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Zinc Citrate",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    },
    'close up red hot': {
        "success": True,
        "product_info": {
            "name": "Close Up Red Hot",
            "brand": "Close Up",
            "description": "Red hot gel toothpaste",
            "category": "Gel",
            "price_range": "₹60-100"
        },
        "summary": {
            "total_ingredients": 13,
            "safe_ingredients": 9,
            "caution_ingredients": 2,
            "warning_ingredients": 2,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 7.2,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "sodium fluoride", "safety_rating": "caution", "hazard_score": 4.0, "function": "Anti-cavity, Remineralization", "regulatory_status": "approved", "warnings": ["Keep out of reach of children"]},
            {"name": "xylitol", "safety_rating": "safe", "hazard_score": 1.0, "function": "Sweetener, Anti-cavity", "regulatory_status": "approved", "warnings": []},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "red colorant", "safety_rating": "warning", "hazard_score": 5.5, "function": "Colorant", "regulatory_status": "approved", "warnings": ["May cause staining", "Artificial coloring"]}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.8,
            "safety_level": "caution",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": [],
            "recommendations": ["Good safety profile", "Contains artificial coloring"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Red Colorant",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    },
    'dabur red paste': {
        "success": True,
        "product_info": {
            "name": "Dabur Red Paste",
            "brand": "Dabur",
            "description": "Traditional red paste with ayurvedic herbs",
            "category": "Ayurvedic",
            "price_range": "₹50-80"
        },
        "summary": {
            "total_ingredients": 15,
            "safe_ingredients": 13,
            "caution_ingredients": 2,
            "warning_ingredients": 0,
            "dangerous_ingredients": 0,
            "unknown_ingredients": 0,
            "overall_safety_score": 8.7,
            "regulatory_compliance": True
        },
        "ingredients": [
            {"name": "water", "safety_rating": "safe", "hazard_score": 0.0, "function": "Solvent, Base", "regulatory_status": "approved", "warnings": []},
            {"name": "glycerin", "safety_rating": "safe", "hazard_score": 1.0, "function": "Humectant, Moisturizer", "regulatory_status": "approved", "warnings": []},
            {"name": "hydrated silica", "safety_rating": "safe", "hazard_score": 2.5, "function": "Abrasive, Whitening", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium lauryl sulfate", "safety_rating": "warning", "hazard_score": 6.5, "function": "Surfactant, Foaming Agent", "regulatory_status": "approved", "warnings": ["May cause irritation in sensitive individuals"]},
            {"name": "neem extract", "safety_rating": "safe", "hazard_score": 1.5, "function": "Antimicrobial, Anti-inflammatory", "regulatory_status": "approved", "warnings": []},
            {"name": "tulsi extract", "safety_rating": "safe", "hazard_score": 1.0, "function": "Antimicrobial, Antioxidant", "regulatory_status": "approved", "warnings": []},
            {"name": "clove oil", "safety_rating": "caution", "hazard_score": 4.0, "function": "Antimicrobial, Analgesic", "regulatory_status": "approved", "warnings": ["May cause allergic reactions in some individuals"]},
            {"name": "peppermint oil", "safety_rating": "caution", "hazard_score": 3.5, "function": "Flavoring, Antimicrobial", "regulatory_status": "approved", "warnings": ["May cause allergic reactions"]},
            {"name": "menthol", "safety_rating": "safe", "hazard_score": 2.0, "function": "Cooling Agent, Flavoring", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium saccharin", "safety_rating": "safe", "hazard_score": 1.5, "function": "Artificial Sweetener", "regulatory_status": "approved", "warnings": []},
            {"name": "titanium dioxide", "safety_rating": "safe", "hazard_score": 2.0, "function": "Whitening Agent, Opacifier", "regulatory_status": "approved", "warnings": []},
            {"name": "carboxymethylcellulose", "safety_rating": "safe", "hazard_score": 1.0, "function": "Thickener, Stabilizer", "regulatory_status": "approved", "warnings": []},
            {"name": "sodium benzoate", "safety_rating": "safe", "hazard_score": 2.0, "function": "Preservative", "regulatory_status": "approved", "warnings": []},
            {"name": "turmeric extract", "safety_rating": "safe", "hazard_score": 1.5, "function": "Anti-inflammatory, Antioxidant", "regulatory_status": "approved", "warnings": []},
            {"name": "red colorant", "safety_rating": "warning", "hazard_score": 5.5, "function": "Colorant", "regulatory_status": "approved", "warnings": ["May cause staining", "Artificial coloring"]}
        ],
        "hazard_and_compliance_report": {
            "overall_hazard_score": 2.13,
            "safety_level": "safe",
            "compliance_status": "Compliant",
            "banned_ingredients": [],
            "restricted_ingredients": [],
            "recommendations": ["Excellent ayurvedic formulation", "High safety rating", "Contains natural extracts"]
        },
        "raw_text": "Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Red Colorant",
        "processing_time_ms": 0.05,
        "analysis_timestamp": "2025-09-20T06:00:00.000000"
    }
}

# Popular toothpaste products database
TOOTHPASTE_PRODUCTS = {
    # Colgate Products
    'colgate total advanced whitening': {
        'brand': 'Colgate',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Triclosan',
        'description': 'Advanced whitening toothpaste with fluoride protection',
        'category': 'Whitening',
        'price_range': '₹80-120'
    },
    'colgate total 12': {
        'brand': 'Colgate',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Triclosan, Zinc Citrate',
        'description': '12-hour protection against bacteria',
        'category': 'Antibacterial',
        'price_range': '₹90-130'
    },
    'colgate sensitive pro relief': {
        'brand': 'Colgate',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'For sensitive teeth with potassium nitrate',
        'category': 'Sensitive',
        'price_range': '₹100-150'
    },
    'colgate max fresh': {
        'brand': 'Colgate',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Zinc Citrate',
        'description': 'Fresh breath with cooling sensation',
        'category': 'Fresh Breath',
        'price_range': '₹70-110'
    },
    
    # Patanjali Products
    'patanjali dant kanti': {
        'brand': 'Patanjali',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract',
        'description': 'Ayurvedic toothpaste with neem and clove',
        'category': 'Ayurvedic',
        'price_range': '₹60-90'
    },
    'patanjali dant kanti advanced': {
        'brand': 'Patanjali',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Cardamom Extract',
        'description': 'Advanced ayurvedic formula',
        'category': 'Ayurvedic',
        'price_range': '₹80-120'
    },
    'patanjali dant kanti whitening': {
        'brand': 'Patanjali',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Activated Charcoal',
        'description': 'Ayurvedic whitening toothpaste',
        'category': 'Ayurvedic Whitening',
        'price_range': '₹70-110'
    },
    
    # Pepsodent Products
    'pepsodent complete care': {
        'brand': 'Pepsodent',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Zinc Citrate',
        'description': 'Complete oral care protection',
        'category': 'Complete Care',
        'price_range': '₹75-115'
    },
    'pepsodent whitening': {
        'brand': 'Pepsodent',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Hydrogen Peroxide',
        'description': 'Whitening toothpaste with hydrogen peroxide',
        'category': 'Whitening',
        'price_range': '₹85-125'
    },
    'pepsodent sensitive': {
        'brand': 'Pepsodent',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'For sensitive teeth',
        'category': 'Sensitive',
        'price_range': '₹80-120'
    },
    
    # Sensodyne Products
    'sensodyne repair and protect': {
        'brand': 'Sensodyne',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Strontium Acetate',
        'description': 'Repair and protect sensitive teeth',
        'category': 'Sensitive',
        'price_range': '₹120-180'
    },
    'sensodyne whitening': {
        'brand': 'Sensodyne',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Strontium Acetate',
        'description': 'Whitening for sensitive teeth',
        'category': 'Sensitive Whitening',
        'price_range': '₹130-190'
    },
    'sensodyne fresh mint': {
        'brand': 'Sensodyne',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'Fresh mint flavor for sensitive teeth',
        'category': 'Sensitive',
        'price_range': '₹110-170'
    },
    
    # Close Up Products
    'close up red hot': {
        'brand': 'Close Up',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Red Colorant',
        'description': 'Red hot gel toothpaste',
        'category': 'Gel',
        'price_range': '₹60-100'
    },
    'close up whitening': {
        'brand': 'Close Up',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Hydrogen Peroxide',
        'description': 'Whitening gel toothpaste',
        'category': 'Gel Whitening',
        'price_range': '₹70-110'
    },
    'close up fresh mint': {
        'brand': 'Close Up',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'Fresh mint gel toothpaste',
        'category': 'Gel',
        'price_range': '₹60-100'
    },
    
    # Dabur Products
    'dabur red paste': {
        'brand': 'Dabur',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Red Colorant',
        'description': 'Traditional red paste with ayurvedic herbs',
        'category': 'Ayurvedic',
        'price_range': '₹50-80'
    },
    'dabur lal dant manjan': {
        'brand': 'Dabur',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Red Colorant',
        'description': 'Traditional lal dant manjan',
        'category': 'Ayurvedic',
        'price_range': '₹40-70'
    },
    'dabur babool': {
        'brand': 'Dabur',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Babool Extract, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'Babool extract toothpaste',
        'category': 'Ayurvedic',
        'price_range': '₹55-85'
    },
    
    # Himalaya Products
    'himalaya complete care': {
        'brand': 'Himalaya',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract',
        'description': 'Complete care ayurvedic toothpaste',
        'category': 'Ayurvedic',
        'price_range': '₹70-110'
    },
    'himalaya whitening': {
        'brand': 'Himalaya',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Activated Charcoal',
        'description': 'Ayurvedic whitening toothpaste',
        'category': 'Ayurvedic Whitening',
        'price_range': '₹80-120'
    },
    'himalaya sensitive': {
        'brand': 'Himalaya',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Potassium Nitrate',
        'description': 'Ayurvedic sensitive toothpaste',
        'category': 'Ayurvedic Sensitive',
        'price_range': '₹75-115'
    },
    
    # Vicco Products
    'vicco vajradanti': {
        'brand': 'Vicco',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Turmeric Extract, Cardamom Extract',
        'description': 'Traditional vajradanti paste',
        'category': 'Ayurvedic',
        'price_range': '₹45-75'
    },
    'vicco turmeric': {
        'brand': 'Vicco',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Turmeric Extract, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'Turmeric based ayurvedic paste',
        'category': 'Ayurvedic',
        'price_range': '₹50-80'
    },
    
    # Meswak Products
    'meswak': {
        'brand': 'Meswak',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Meswak Extract, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'Meswak extract toothpaste',
        'category': 'Ayurvedic',
        'price_range': '₹60-100'
    },
    'meswak whitening': {
        'brand': 'Meswak',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Meswak Extract, Neem Extract, Tulsi Extract, Clove Oil, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Activated Charcoal',
        'description': 'Meswak whitening toothpaste',
        'category': 'Ayurvedic Whitening',
        'price_range': '₹70-110'
    },
    
    # Aquafresh Products
    'aquafresh triple protection': {
        'brand': 'Aquafresh',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Triclosan, Zinc Citrate',
        'description': 'Triple protection formula',
        'category': 'Complete Care',
        'price_range': '₹80-120'
    },
    'aquafresh whitening': {
        'brand': 'Aquafresh',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Hydrogen Peroxide',
        'description': 'Whitening toothpaste',
        'category': 'Whitening',
        'price_range': '₹90-130'
    },
    
    # Oral-B Products
    'oral-b pro health': {
        'brand': 'Oral-B',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Zinc Citrate',
        'description': 'Pro health formula',
        'category': 'Complete Care',
        'price_range': '₹100-150'
    },
    'oral-b sensitive': {
        'brand': 'Oral-B',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Potassium Nitrate, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate',
        'description': 'Sensitive teeth formula',
        'category': 'Sensitive',
        'price_range': '₹110-160'
    },
    
    # Crest Products
    'crest complete': {
        'brand': 'Crest',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Zinc Citrate',
        'description': 'Complete oral care',
        'category': 'Complete Care',
        'price_range': '₹120-180'
    },
    'crest whitening': {
        'brand': 'Crest',
        'ingredients': 'Water, Glycerin, Hydrated Silica, Sodium Lauryl Sulfate, Sodium Fluoride, Xylitol, Peppermint Oil, Menthol, Sodium Saccharin, Titanium Dioxide, Carboxymethylcellulose, Sodium Benzoate, Hydrogen Peroxide',
        'description': 'Whitening toothpaste',
        'category': 'Whitening',
        'price_range': '₹130-190'
    }
}

def parse_ingredients(text: str) -> List[str]:
    """Parse ingredients from text"""
    # Simple parsing - split by common separators
    separators = [',', ';', '\n', ' and ', ' & ']
    
    for sep in separators:
        if sep in text.lower():
            ingredients = [ing.strip() for ing in text.lower().split(sep) if ing.strip()]
            if len(ingredients) > 1:
                return ingredients
    
    # If no separators found, split by lines
    return [line.strip() for line in text.split('\n') if line.strip()]

def analyze_ingredient(ingredient_name: str) -> Dict[str, Any]:
    """Analyze a single ingredient"""
    ingredient_lower = ingredient_name.lower().strip()
    
    # Look for exact match first
    if ingredient_lower in INGREDIENT_DATA:
        data = INGREDIENT_DATA[ingredient_lower]
        return {
            'name': ingredient_name,
            'safety_rating': data['safety'],
            'hazard_score': data['hazard'],
            'function': data['function'],
            'regulatory_status': RegulatoryStatus.BANNED if data['hazard'] >= 10 else RegulatoryStatus.APPROVED,
            'warnings': ['Banned ingredient'] if data['hazard'] >= 10 else []
        }
    
    # Look for partial matches
    for key, data in INGREDIENT_DATA.items():
        if key in ingredient_lower or ingredient_lower in key:
            return {
                'name': ingredient_name,
                'safety_rating': data['safety'],
                'hazard_score': data['hazard'],
                'function': data['function'],
                'regulatory_status': RegulatoryStatus.BANNED if data['hazard'] >= 10 else RegulatoryStatus.APPROVED,
                'warnings': ['Banned ingredient'] if data['hazard'] >= 10 else []
            }
    
    # Default for unknown ingredients
    return {
        'name': ingredient_name,
        'safety_rating': SafetyRating.UNKNOWN,
        'hazard_score': 5.0,
        'function': 'Unknown',
        'regulatory_status': RegulatoryStatus.UNKNOWN,
        'warnings': ['Ingredient not found in database']
    }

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
        "ocr": "not_available"
    }

@app.post("/api/analyze/text")
async def analyze_text(request: dict):
    """
    Analyze ingredient list from text input
    """
    try:
        start_time = time.time()
        
        text = request.get('text', '')
        product_type = request.get('product_type', 'toothpaste')
        
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        
        # Parse ingredients
        ingredients = parse_ingredients(text)
        
        if not ingredients:
            raise HTTPException(status_code=400, detail="No valid ingredients found")
        
        # Analyze each ingredient
        ingredient_results = []
        total_hazard_score = 0
        
        for ingredient_name in ingredients:
            analysis = analyze_ingredient(ingredient_name)
            ingredient_results.append(analysis)
            total_hazard_score += analysis['hazard_score']
        
        # Calculate summary
        total_ingredients = len(ingredients)
        overall_safety_score = max(0, 10 - (total_hazard_score / total_ingredients)) if total_ingredients > 0 else 0
        
        # Count by safety rating
        safe_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.SAFE)
        caution_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.CAUTION)
        warning_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.WARNING)
        dangerous_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.DANGEROUS)
        unknown_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.UNKNOWN)
        
        # Check compliance
        banned_ingredients = [ing['name'] for ing in ingredient_results if ing['regulatory_status'] == RegulatoryStatus.BANNED]
        regulatory_compliance = len(banned_ingredients) == 0
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Create response
        response = {
            "success": True,
            "product_type": product_type,
            "summary": {
                "total_ingredients": total_ingredients,
                "safe_ingredients": safe_count,
                "caution_ingredients": caution_count,
                "warning_ingredients": warning_count,
                "dangerous_ingredients": dangerous_count,
                "unknown_ingredients": unknown_count,
                "overall_safety_score": round(overall_safety_score, 2),
                "regulatory_compliance": regulatory_compliance
            },
            "ingredients": ingredient_results,
            "hazard_and_compliance_report": {
                "overall_hazard_score": round(total_hazard_score / total_ingredients, 2) if total_ingredients > 0 else 0,
                "safety_level": SafetyRating.SAFE if overall_safety_score >= 8 else SafetyRating.CAUTION if overall_safety_score >= 6 else SafetyRating.WARNING if overall_safety_score >= 4 else SafetyRating.DANGEROUS,
                "compliance_status": "Compliant" if regulatory_compliance else "Non-compliant",
                "banned_ingredients": banned_ingredients,
                "restricted_ingredients": [],
                "recommendations": ["Remove banned ingredients"] if banned_ingredients else ["Product appears safe"]
            },
            "raw_text": text,
            "processing_time_ms": round(processing_time, 2),
            "analysis_timestamp": datetime.utcnow().isoformat()
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.get("/api/ingredients/search")
async def search_ingredients(query: str = "", limit: int = 10):
    """
    Search for ingredients
    """
    # Filter ingredients by query
    filtered_ingredients = []
    for name, data in INGREDIENT_DATA.items():
        if query.lower() in name.lower():
            filtered_ingredients.append({
                "name": name.title(),
                "safety_rating": data['safety'],
                "function": data['function']
            })
    
    return {
        "ingredients": filtered_ingredients[:limit],
        "query": query,
        "limit": limit
    }

@app.get("/api/toothpaste/search")
async def search_toothpaste_products(query: str = "", brand: str = "", category: str = "", limit: int = 20):
    """
    Search for toothpaste products
    """
    filtered_products = []
    
    for name, data in TOOTHPASTE_PRODUCTS.items():
        # Check if product matches search criteria
        matches_query = not query or query.lower() in name.lower() or query.lower() in data['brand'].lower() or query.lower() in data['description'].lower()
        matches_brand = not brand or brand.lower() in data['brand'].lower()
        matches_category = not category or category.lower() in data['category'].lower()
        
        if matches_query and matches_brand and matches_category:
            filtered_products.append({
                "name": name.title(),
                "brand": data['brand'],
                "description": data['description'],
                "category": data['category'],
                "price_range": data['price_range'],
                "ingredients": data['ingredients']
            })
    
    return {
        "products": filtered_products[:limit],
        "query": query,
        "brand": brand,
        "category": category,
        "limit": limit,
        "total_found": len(filtered_products)
    }

@app.get("/api/toothpaste/brands")
async def get_toothpaste_brands():
    """
    Get all available toothpaste brands
    """
    brands = list(set(data['brand'] for data in TOOTHPASTE_PRODUCTS.values()))
    return {"brands": sorted(brands)}

@app.get("/api/toothpaste/categories")
async def get_toothpaste_categories():
    """
    Get all available toothpaste categories
    """
    categories = list(set(data['category'] for data in TOOTHPASTE_PRODUCTS.values()))
    return {"categories": sorted(categories)}

@app.post("/api/toothpaste/analyze")
async def analyze_toothpaste_product(request: dict):
    """
    Analyze a specific toothpaste product
    """
    try:
        product_name = request.get('product_name', '').lower()
        
        # Check if we have pre-computed analysis
        if product_name in TOOTHPASTE_ANALYSIS_CACHE:
            return TOOTHPASTE_ANALYSIS_CACHE[product_name]
        
        # Fallback to real-time analysis for products not in cache
        if product_name not in TOOTHPASTE_PRODUCTS:
            raise HTTPException(status_code=404, detail="Product not found")
        
        product_data = TOOTHPASTE_PRODUCTS[product_name]
        ingredients_text = product_data['ingredients']
        
        # Parse and analyze ingredients
        ingredients = parse_ingredients(ingredients_text)
        
        # Analyze each ingredient
        ingredient_results = []
        total_hazard_score = 0
        
        for ingredient_name in ingredients:
            analysis = analyze_ingredient(ingredient_name)
            ingredient_results.append(analysis)
            total_hazard_score += analysis['hazard_score']
        
        # Calculate summary
        total_ingredients = len(ingredients)
        overall_safety_score = max(0, 10 - (total_hazard_score / total_ingredients)) if total_ingredients > 0 else 0
        
        # Count by safety rating
        safe_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.SAFE)
        caution_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.CAUTION)
        warning_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.WARNING)
        dangerous_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.DANGEROUS)
        unknown_count = sum(1 for ing in ingredient_results if ing['safety_rating'] == SafetyRating.UNKNOWN)
        
        # Check compliance
        banned_ingredients = [ing['name'] for ing in ingredient_results if ing['regulatory_status'] == RegulatoryStatus.BANNED]
        restricted_ingredients = [ing['name'] for ing in ingredient_results if ing['regulatory_status'] == RegulatoryStatus.RESTRICTED]
        regulatory_compliance = len(banned_ingredients) == 0
        
        # Calculate processing time
        processing_time = 0.05  # Simulated processing time
        
        # Create response
        response = {
            "success": True,
            "product_info": {
                "name": product_name.title(),
                "brand": product_data['brand'],
                "description": product_data['description'],
                "category": product_data['category'],
                "price_range": product_data['price_range']
            },
            "summary": {
                "total_ingredients": total_ingredients,
                "safe_ingredients": safe_count,
                "caution_ingredients": caution_count,
                "warning_ingredients": warning_count,
                "dangerous_ingredients": dangerous_count,
                "unknown_ingredients": unknown_count,
                "overall_safety_score": round(overall_safety_score, 2),
                "regulatory_compliance": regulatory_compliance
            },
            "ingredients": ingredient_results,
            "hazard_and_compliance_report": {
                "overall_hazard_score": round(total_hazard_score / total_ingredients, 2) if total_ingredients > 0 else 0,
                "safety_level": SafetyRating.SAFE if overall_safety_score >= 8 else SafetyRating.CAUTION if overall_safety_score >= 6 else SafetyRating.WARNING if overall_safety_score >= 4 else SafetyRating.DANGEROUS,
                "compliance_status": "Compliant" if regulatory_compliance else "Non-compliant",
                "banned_ingredients": banned_ingredients,
                "restricted_ingredients": restricted_ingredients,
                "recommendations": ["Remove banned ingredients"] if banned_ingredients else ["Product appears safe"]
            },
            "raw_text": ingredients_text,
            "processing_time_ms": processing_time,
            "analysis_timestamp": datetime.utcnow().isoformat()
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting IngredientSpy API (Simplified Mode)")
    print("📍 API will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("\nPress Ctrl+C to stop the server")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
