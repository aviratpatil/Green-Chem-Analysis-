"""
Database Population Script for IngredientSpy
Populates the database with Indian cosmetic ingredient data and regulatory standards
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import from app
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, create_tables
from app.models.database import Ingredient, RegulatoryStandard, Product
from app.models.schemas import SafetyRating, RegulatoryStatus, ProductType
from datetime import datetime

def populate_ingredients():
    """Populate ingredients table with Indian cosmetic data"""
    
    # Indian cosmetic ingredients data
    ingredients_data = [
        # Safe ingredients
        {
            'name': 'Water',
            'description': 'Purified water used as a base in cosmetic formulations',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 0.0,
            'function': 'Solvent, Base',
            'concentration_range': '50-90%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': ''
        },
        {
            'name': 'Glycerin',
            'description': 'Humectant that helps retain moisture in skin and hair',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 1.0,
            'function': 'Humectant, Moisturizer',
            'concentration_range': '1-15%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': ''
        },
        {
            'name': 'Coconut Oil',
            'description': 'Natural oil with moisturizing and conditioning properties',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 1.5,
            'function': 'Emollient, Conditioner',
            'concentration_range': '1-20%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': ''
        },
        {
            'name': 'Aloe Vera Extract',
            'description': 'Plant extract with soothing and moisturizing properties',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 1.0,
            'function': 'Soothing Agent, Moisturizer',
            'concentration_range': '0.1-5%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': ''
        },
        {
            'name': 'Sodium Fluoride',
            'description': 'Fluoride compound used in toothpaste for cavity prevention',
            'safety_rating': SafetyRating.CAUTION,
            'hazard_score': 3.0,
            'function': 'Cavity Prevention, Remineralization',
            'concentration_range': '0.1-0.15%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 0.15,
            'warnings': 'Keep out of reach of children, do not swallow'
        },
        
        # Caution ingredients
        {
            'name': 'Sodium Lauryl Sulfate',
            'description': 'Surfactant used for foaming and cleansing',
            'safety_rating': SafetyRating.WARNING,
            'hazard_score': 6.5,
            'function': 'Surfactant, Foaming Agent',
            'concentration_range': '1-5%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 5.0,
            'warnings': 'May cause skin irritation in sensitive individuals'
        },
        {
            'name': 'Cocamidopropyl Betaine',
            'description': 'Mild surfactant derived from coconut oil',
            'safety_rating': SafetyRating.CAUTION,
            'hazard_score': 4.0,
            'function': 'Surfactant, Foaming Agent',
            'concentration_range': '1-10%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 10.0,
            'warnings': 'May cause allergic reactions in some individuals'
        },
        {
            'name': 'Triclosan',
            'description': 'Antimicrobial agent used in some toothpastes',
            'safety_rating': SafetyRating.WARNING,
            'hazard_score': 7.0,
            'function': 'Antimicrobial, Preservative',
            'concentration_range': '0.1-0.3%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 0.3,
            'warnings': 'Limited use due to potential health concerns'
        },
        
        # Warning ingredients
        {
            'name': 'Methylparaben',
            'description': 'Synthetic preservative to prevent bacterial growth',
            'safety_rating': SafetyRating.WARNING,
            'hazard_score': 6.0,
            'function': 'Preservative',
            'concentration_range': '0.1-0.4%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 0.4,
            'warnings': 'May cause allergic reactions, endocrine disruption concerns'
        },
        {
            'name': 'Propylparaben',
            'description': 'Synthetic preservative to prevent bacterial growth',
            'safety_rating': SafetyRating.WARNING,
            'hazard_score': 6.5,
            'function': 'Preservative',
            'concentration_range': '0.1-0.4%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 0.4,
            'warnings': 'May cause allergic reactions, endocrine disruption concerns'
        },
        {
            'name': 'Fragrance',
            'description': 'Synthetic or natural fragrance compounds',
            'safety_rating': SafetyRating.WARNING,
            'hazard_score': 6.0,
            'function': 'Fragrance',
            'concentration_range': '0.1-2%',
            'regulatory_status': RegulatoryStatus.RESTRICTED,
            'cdsco_status': 'Restricted',
            'bis_status': 'Restricted',
            'max_concentration_percentage': 2.0,
            'warnings': 'May cause allergic reactions, contains multiple chemicals'
        },
        
        # Dangerous ingredients
        {
            'name': 'Formaldehyde',
            'description': 'Preservative and disinfectant (banned in cosmetics)',
            'safety_rating': SafetyRating.DANGEROUS,
            'hazard_score': 10.0,
            'function': 'Preservative (Banned)',
            'concentration_range': '0%',
            'regulatory_status': RegulatoryStatus.BANNED,
            'cdsco_status': 'Banned',
            'bis_status': 'Banned',
            'max_concentration_percentage': 0.0,
            'warnings': 'BANNED: Carcinogenic, causes skin irritation and allergic reactions'
        },
        {
            'name': 'Lead',
            'description': 'Heavy metal (banned in cosmetics)',
            'safety_rating': SafetyRating.DANGEROUS,
            'hazard_score': 10.0,
            'function': 'Banned Heavy Metal',
            'concentration_range': '0%',
            'regulatory_status': RegulatoryStatus.BANNED,
            'cdsco_status': 'Banned',
            'bis_status': 'Banned',
            'max_concentration_percentage': 0.0,
            'warnings': 'BANNED: Neurotoxic, causes developmental issues'
        },
        {
            'name': 'Mercury',
            'description': 'Heavy metal (banned in cosmetics)',
            'safety_rating': SafetyRating.DANGEROUS,
            'hazard_score': 10.0,
            'function': 'Banned Heavy Metal',
            'concentration_range': '0%',
            'regulatory_status': RegulatoryStatus.BANNED,
            'cdsco_status': 'Banned',
            'bis_status': 'Banned',
            'max_concentration_percentage': 0.0,
            'warnings': 'BANNED: Highly toxic, causes neurological damage'
        },
        
        # Indian-specific ingredients
        {
            'name': 'Neem Extract',
            'description': 'Traditional Indian herb with antimicrobial properties',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 2.0,
            'function': 'Antimicrobial, Anti-inflammatory',
            'concentration_range': '0.1-5%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': ''
        },
        {
            'name': 'Turmeric Extract',
            'description': 'Traditional Indian spice with anti-inflammatory properties',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 2.5,
            'function': 'Anti-inflammatory, Antioxidant',
            'concentration_range': '0.1-3%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': 'May stain skin temporarily'
        },
        {
            'name': 'Sandalwood Extract',
            'description': 'Traditional Indian wood extract with soothing properties',
            'safety_rating': SafetyRating.SAFE,
            'hazard_score': 1.5,
            'function': 'Soothing Agent, Fragrance',
            'concentration_range': '0.1-2%',
            'regulatory_status': RegulatoryStatus.APPROVED,
            'cdsco_status': 'Approved',
            'bis_status': 'Approved',
            'max_concentration_percentage': None,
            'warnings': ''
        }
    ]
    
    return ingredients_data

def populate_regulatory_standards():
    """Populate regulatory standards table"""
    
    regulatory_data = [
        # CDSCO Standards
        {
            'standard_name': 'CDSCO Cosmetic Regulations 2020',
            'standard_type': 'CDSCO',
            'ingredient_name': 'Sodium Lauryl Sulfate',
            'status': RegulatoryStatus.RESTRICTED,
            'max_concentration': 5.0,
            'restrictions': 'Maximum 5% concentration allowed',
            'effective_date': datetime(2020, 1, 1)
        },
        {
            'standard_name': 'CDSCO Cosmetic Regulations 2020',
            'standard_type': 'CDSCO',
            'ingredient_name': 'Triclosan',
            'status': RegulatoryStatus.RESTRICTED,
            'max_concentration': 0.3,
            'restrictions': 'Maximum 0.3% concentration allowed',
            'effective_date': datetime(2020, 1, 1)
        },
        {
            'standard_name': 'CDSCO Cosmetic Regulations 2020',
            'standard_type': 'CDSCO',
            'ingredient_name': 'Formaldehyde',
            'status': RegulatoryStatus.BANNED,
            'max_concentration': 0.0,
            'restrictions': 'Completely banned in cosmetic products',
            'effective_date': datetime(2020, 1, 1)
        },
        {
            'standard_name': 'CDSCO Cosmetic Regulations 2020',
            'standard_type': 'CDSCO',
            'ingredient_name': 'Lead',
            'status': RegulatoryStatus.BANNED,
            'max_concentration': 0.0,
            'restrictions': 'Completely banned in cosmetic products',
            'effective_date': datetime(2020, 1, 1)
        },
        {
            'standard_name': 'CDSCO Cosmetic Regulations 2020',
            'standard_type': 'CDSCO',
            'ingredient_name': 'Mercury',
            'status': RegulatoryStatus.BANNED,
            'max_concentration': 0.0,
            'restrictions': 'Completely banned in cosmetic products',
            'effective_date': datetime(2020, 1, 1)
        },
        
        # BIS Standards
        {
            'standard_name': 'BIS IS 10284:2018 - Toothpaste',
            'standard_type': 'BIS',
            'ingredient_name': 'Sodium Fluoride',
            'status': RegulatoryStatus.RESTRICTED,
            'max_concentration': 0.15,
            'restrictions': 'Maximum 0.15% fluoride content in toothpaste',
            'effective_date': datetime(2018, 1, 1)
        },
        {
            'standard_name': 'BIS IS 10284:2018 - Toothpaste',
            'standard_type': 'BIS',
            'ingredient_name': 'Stannous Fluoride',
            'status': RegulatoryStatus.RESTRICTED,
            'max_concentration': 0.4,
            'restrictions': 'Maximum 0.4% stannous fluoride in toothpaste',
            'effective_date': datetime(2018, 1, 1)
        },
        {
            'standard_name': 'BIS IS 10284:2018 - Toothpaste',
            'standard_type': 'BIS',
            'ingredient_name': 'Abrasive Agents',
            'status': RegulatoryStatus.RESTRICTED,
            'max_concentration': 50.0,
            'restrictions': 'Maximum 50% abrasive content, pH not to exceed 10.5',
            'effective_date': datetime(2018, 1, 1)
        },
        {
            'standard_name': 'BIS IS 10284:2018 - Toothpaste',
            'standard_type': 'BIS',
            'ingredient_name': 'Heavy Metals',
            'status': RegulatoryStatus.RESTRICTED,
            'max_concentration': 0.001,
            'restrictions': 'Maximum 1 ppm heavy metals content',
            'effective_date': datetime(2018, 1, 1)
        }
    ]
    
    return regulatory_data

def populate_products():
    """Populate products table with sample Indian products"""
    
    products_data = [
        {
            'name': 'Colgate Total Advanced Whitening',
            'brand': 'Colgate',
            'product_type': ProductType.TOOTHPASTE,
            'description': 'Advanced whitening toothpaste with fluoride',
            'overall_hazard_score': 4.2,
            'safety_level': SafetyRating.CAUTION,
            'compliance_status': 'Compliant',
            'ingredient_count': 12
        },
        {
            'name': 'Patanjali Dant Kanti',
            'brand': 'Patanjali',
            'product_type': ProductType.TOOTHPASTE,
            'description': 'Ayurvedic toothpaste with neem and clove',
            'overall_hazard_score': 2.1,
            'safety_level': SafetyRating.SAFE,
            'compliance_status': 'Compliant',
            'ingredient_count': 8
        },
        {
            'name': 'Dove Intense Repair Shampoo',
            'brand': 'Dove',
            'product_type': ProductType.SHAMPOO,
            'description': 'Repairing shampoo for damaged hair',
            'overall_hazard_score': 5.8,
            'safety_level': SafetyRating.WARNING,
            'compliance_status': 'Compliant',
            'ingredient_count': 15
        },
        {
            'name': 'Himalaya Herbals Gentle Daily Care Shampoo',
            'brand': 'Himalaya',
            'product_type': ProductType.SHAMPOO,
            'description': 'Gentle daily care shampoo with herbs',
            'overall_hazard_score': 3.2,
            'safety_level': SafetyRating.CAUTION,
            'compliance_status': 'Compliant',
            'ingredient_count': 10
        },
        {
            'name': 'Dettol Original Soap',
            'brand': 'Dettol',
            'product_type': ProductType.SOAP,
            'description': 'Antiseptic soap for daily hygiene',
            'overall_hazard_score': 6.1,
            'safety_level': SafetyRating.WARNING,
            'compliance_status': 'Compliant',
            'ingredient_count': 8
        },
        {
            'name': 'Mysore Sandal Soap',
            'brand': 'Mysore Sandal',
            'product_type': ProductType.SOAP,
            'description': 'Traditional sandalwood soap',
            'overall_hazard_score': 2.8,
            'safety_level': SafetyRating.SAFE,
            'compliance_status': 'Compliant',
            'ingredient_count': 6
        }
    ]
    
    return products_data

def main():
    """Main function to populate database"""
    print("Creating database tables...")
    create_tables()
    
    print("Populating ingredients...")
    ingredients_data = populate_ingredients()
    
    print("Populating regulatory standards...")
    regulatory_data = populate_regulatory_standards()
    
    print("Populating products...")
    products_data = populate_products()
    
    # Insert data into database
    db = SessionLocal()
    
    try:
        # Insert ingredients
        for ingredient_data in ingredients_data:
            ingredient = Ingredient(**ingredient_data)
            db.add(ingredient)
        
        # Insert regulatory standards
        for regulatory_data_item in regulatory_data:
            regulatory = RegulatoryStandard(**regulatory_data_item)
            db.add(regulatory)
        
        # Insert products
        for product_data in products_data:
            product = Product(**product_data)
            db.add(product)
        
        db.commit()
        print(f"Successfully populated database with {len(ingredients_data)} ingredients, {len(regulatory_data)} regulatory standards, and {len(products_data)} products.")
        
    except Exception as e:
        print(f"Error populating database: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
