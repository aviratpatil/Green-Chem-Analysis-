"""
SQLAlchemy database models for IngredientSpy
"""

from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

Base = declarative_base()

class SafetyRatingEnum(enum.Enum):
    """Safety rating enumeration"""
    SAFE = "safe"
    CAUTION = "caution"
    WARNING = "warning"
    DANGEROUS = "dangerous"
    UNKNOWN = "unknown"

class RegulatoryStatusEnum(enum.Enum):
    """Regulatory status enumeration"""
    APPROVED = "approved"
    RESTRICTED = "restricted"
    BANNED = "banned"
    PENDING = "pending"
    UNKNOWN = "unknown"

class ProductTypeEnum(enum.Enum):
    """Product type enumeration"""
    TOOTHPASTE = "toothpaste"
    SHAMPOO = "shampoo"
    SOAP = "soap"

class Ingredient(Base):
    """Ingredients table"""
    __tablename__ = "ingredients"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text)
    safety_rating = Column(SQLEnum(SafetyRatingEnum), nullable=False, default=SafetyRatingEnum.UNKNOWN)
    hazard_score = Column(Float, default=0.0)
    function = Column(String(255))
    concentration_range = Column(String(100))
    regulatory_status = Column(SQLEnum(RegulatoryStatusEnum), nullable=False, default=RegulatoryStatusEnum.UNKNOWN)
    cdsco_status = Column(String(255))
    bis_status = Column(String(255))
    max_concentration_percentage = Column(Float)
    warnings = Column(Text)  # JSON string of warnings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    product_ingredients = relationship("ProductIngredient", back_populates="ingredient")

class Product(Base):
    """Products table for pre-analyzed products"""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    brand = Column(String(255), index=True)
    product_type = Column(SQLEnum(ProductTypeEnum), nullable=False)
    description = Column(Text)
    overall_hazard_score = Column(Float)
    safety_level = Column(SQLEnum(SafetyRatingEnum))
    compliance_status = Column(String(100))
    ingredient_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    product_ingredients = relationship("ProductIngredient", back_populates="product")

class ProductIngredient(Base):
    """Junction table for products and ingredients"""
    __tablename__ = "product_ingredients"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False)
    concentration_estimate = Column(String(100))
    position_in_list = Column(Integer)
    is_primary_ingredient = Column(Boolean, default=False)
    
    # Relationships
    product = relationship("Product", back_populates="product_ingredients")
    ingredient = relationship("Ingredient", back_populates="product_ingredients")

class AnalysisCache(Base):
    """Cache table for analysis results"""
    __tablename__ = "analysis_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String(255), unique=True, index=True, nullable=False)
    analysis_data = Column(Text, nullable=False)  # JSON string
    product_type = Column(SQLEnum(ProductTypeEnum), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
class RegulatoryStandard(Base):
    """Regulatory standards table for CDSCO and BIS"""
    __tablename__ = "regulatory_standards"
    
    id = Column(Integer, primary_key=True, index=True)
    standard_name = Column(String(255), nullable=False)
    standard_type = Column(String(100), nullable=False)  # CDSCO, BIS, etc.
    ingredient_name = Column(String(255), nullable=False)
    status = Column(SQLEnum(RegulatoryStatusEnum), nullable=False)
    max_concentration = Column(Float)
    restrictions = Column(Text)
    effective_date = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
