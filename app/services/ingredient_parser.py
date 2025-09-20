"""
Ingredient Parser Service for extracting and cleaning ingredient lists
"""

import re
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class IngredientParser:
    """Service for parsing and cleaning ingredient lists"""
    
    def __init__(self):
        """Initialize ingredient parser"""
        # Common ingredient separators
        self.separators = [
            r',\s*',           # Comma with optional space
            r';\s*',           # Semicolon with optional space
            r'\n\s*',          # Newline with optional space
            r'\s+and\s+',      # "and" with spaces
            r'\s+&\s+',        # "&" with spaces
        ]
        
        # Common ingredient list prefixes/suffixes to remove
        self.prefixes_to_remove = [
            r'^ingredients?\s*:?\s*',
            r'^contains?\s*:?\s*',
            r'^composition\s*:?\s*',
            r'^formula\s*:?\s*',
        ]
        
        # Common non-ingredient patterns
        self.non_ingredient_patterns = [
            r'^net\s+weight\s*:?\s*',
            r'^weight\s*:?\s*',
            r'^volume\s*:?\s*',
            r'^size\s*:?\s*',
            r'^manufactured\s+by\s*:?\s*',
            r'^made\s+in\s*:?\s*',
            r'^imported\s+by\s*:?\s*',
            r'^distributed\s+by\s*:?\s*',
            r'^batch\s+no\s*:?\s*',
            r'^mfg\s+date\s*:?\s*',
            r'^exp\s+date\s*:?\s*',
            r'^best\s+before\s*:?\s*',
            r'^directions?\s*:?\s*',
            r'^usage\s*:?\s*',
            r'^warnings?\s*:?\s*',
            r'^caution\s*:?\s*',
            r'^keep\s+out\s+of\s+reach\s+of\s+children',
            r'^for\s+external\s+use\s+only',
            r'^avoid\s+contact\s+with\s+eyes',
        ]
    
    def parse_ingredients(self, text: str) -> List[str]:
        """
        Parse ingredient list from text
        
        Args:
            text: Raw text containing ingredient list
            
        Returns:
            List of cleaned ingredient names
        """
        try:
            # Clean the input text
            cleaned_text = self._clean_input_text(text)
            
            # Split into potential ingredients
            ingredients = self._split_ingredients(cleaned_text)
            
            # Clean and validate each ingredient
            cleaned_ingredients = []
            for ingredient in ingredients:
                cleaned = self._clean_ingredient(ingredient)
                if cleaned and self._is_valid_ingredient(cleaned):
                    cleaned_ingredients.append(cleaned)
            
            # Remove duplicates while preserving order
            unique_ingredients = self._remove_duplicates(cleaned_ingredients)
            
            logger.info(f"Parsed {len(unique_ingredients)} ingredients from text")
            return unique_ingredients
            
        except Exception as e:
            logger.error(f"Ingredient parsing failed: {str(e)}")
            return []
    
    def _clean_input_text(self, text: str) -> str:
        """Clean input text before parsing"""
        if not text:
            return ""
        
        # Convert to lowercase for processing
        text = text.lower()
        
        # Remove common prefixes
        for pattern in self.prefixes_to_remove:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _split_ingredients(self, text: str) -> List[str]:
        """Split text into potential ingredients"""
        if not text:
            return []
        
        # Try different separators
        for separator in self.separators:
            if re.search(separator, text):
                ingredients = re.split(separator, text)
                if len(ingredients) > 1:
                    return [ing.strip() for ing in ingredients if ing.strip()]
        
        # If no separators found, split by lines
        lines = text.split('\n')
        return [line.strip() for line in lines if line.strip()]
    
    def _clean_ingredient(self, ingredient: str) -> str:
        """Clean individual ingredient"""
        if not ingredient:
            return ""
        
        # Remove common suffixes
        ingredient = re.sub(r'\s*\([^)]*\)\s*$', '', ingredient)  # Remove trailing parentheses
        ingredient = re.sub(r'\s*\[[^\]]*\]\s*$', '', ingredient)  # Remove trailing brackets
        ingredient = re.sub(r'\s*%.*$', '', ingredient)  # Remove percentage info
        ingredient = re.sub(r'\s*\d+.*$', '', ingredient)  # Remove trailing numbers
        
        # Remove common non-ingredient patterns
        for pattern in self.non_ingredient_patterns:
            if re.match(pattern, ingredient, re.IGNORECASE):
                return ""
        
        # Clean up whitespace
        ingredient = re.sub(r'\s+', ' ', ingredient).strip()
        
        # Capitalize first letter of each word
        ingredient = ' '.join(word.capitalize() for word in ingredient.split())
        
        return ingredient
    
    def _is_valid_ingredient(self, ingredient: str) -> bool:
        """Check if ingredient is valid"""
        if not ingredient or len(ingredient) < 2:
            return False
        
        # Check for common non-ingredient patterns
        for pattern in self.non_ingredient_patterns:
            if re.match(pattern, ingredient, re.IGNORECASE):
                return False
        
        # Check for very short ingredients (likely OCR errors)
        if len(ingredient) < 3:
            return False
        
        # Check for ingredients that are mostly numbers or symbols
        if re.match(r'^[\d\s\-_\.]+$', ingredient):
            return False
        
        return True
    
    def _remove_duplicates(self, ingredients: List[str]) -> List[str]:
        """Remove duplicates while preserving order"""
        seen = set()
        unique_ingredients = []
        
        for ingredient in ingredients:
            # Normalize for comparison
            normalized = re.sub(r'\s+', ' ', ingredient.lower().strip())
            if normalized not in seen:
                seen.add(normalized)
                unique_ingredients.append(ingredient)
        
        return unique_ingredients
    
    def extract_concentration_info(self, ingredient_text: str) -> Tuple[str, Optional[str]]:
        """
        Extract concentration information from ingredient text
        
        Args:
            ingredient_text: Text containing ingredient and concentration
            
        Returns:
            Tuple of (ingredient_name, concentration_info)
        """
        # Look for percentage patterns
        percentage_pattern = r'(\d+(?:\.\d+)?)\s*%'
        match = re.search(percentage_pattern, ingredient_text)
        
        if match:
            concentration = match.group(1) + '%'
            ingredient_name = re.sub(percentage_pattern, '', ingredient_text).strip()
            return ingredient_name, concentration
        
        # Look for range patterns
        range_pattern = r'(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*%'
        match = re.search(range_pattern, ingredient_text)
        
        if match:
            concentration = f"{match.group(1)}-{match.group(2)}%"
            ingredient_name = re.sub(range_pattern, '', ingredient_text).strip()
            return ingredient_name, concentration
        
        # Look for "up to" patterns
        upto_pattern = r'up\s+to\s+(\d+(?:\.\d+)?)\s*%'
        match = re.search(upto_pattern, ingredient_text, re.IGNORECASE)
        
        if match:
            concentration = f"up to {match.group(1)}%"
            ingredient_name = re.sub(upto_pattern, '', ingredient_text, flags=re.IGNORECASE).strip()
            return ingredient_name, concentration
        
        return ingredient_text, None
