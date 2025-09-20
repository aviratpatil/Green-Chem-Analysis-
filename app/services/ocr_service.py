"""
OCR Service for extracting text from product images
"""

import pytesseract
from PIL import Image
import io
import cv2
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class OCRService:
    """Service for Optical Character Recognition"""
    
    def __init__(self):
        """Initialize OCR service"""
        # Configure tesseract path if provided
        if hasattr(self, 'tesseract_path') and self.tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = self.tesseract_path
    
    async def extract_text_from_image(self, image_data: bytes) -> str:
        """
        Extract text from image data using OCR
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            Extracted text string
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(image)
            
            # Extract text using pytesseract
            text = pytesseract.image_to_string(
                processed_image,
                config='--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,;:()[]{}%/- '
            )
            
            # Clean up the extracted text
            cleaned_text = self._clean_extracted_text(text)
            
            logger.info(f"OCR extracted {len(cleaned_text)} characters")
            return cleaned_text
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            raise Exception(f"Failed to extract text from image: {str(e)}")
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image to improve OCR accuracy
        
        Args:
            image: PIL Image object
            
        Returns:
            Preprocessed PIL Image
        """
        try:
            # Convert PIL to OpenCV format
            opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Convert to grayscale
            gray = cv2.cvtColor(opencv_image, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            
            # Morphological operations to clean up
            kernel = np.ones((1, 1), np.uint8)
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            # Convert back to PIL Image
            processed_image = Image.fromarray(cleaned)
            
            return processed_image
            
        except Exception as e:
            logger.warning(f"Image preprocessing failed, using original: {str(e)}")
            return image
    
    def _clean_extracted_text(self, text: str) -> str:
        """
        Clean and normalize extracted text
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace and normalize line breaks
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Remove lines that are too short (likely OCR errors)
        cleaned_lines = [line for line in lines if len(line) > 2]
        
        # Join lines with proper spacing
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Remove common OCR artifacts
        artifacts = ['|', '||', '|||', '___', '...']
        for artifact in artifacts:
            cleaned_text = cleaned_text.replace(artifact, '')
        
        return cleaned_text.strip()
    
    def get_supported_languages(self) -> list:
        """Get list of supported OCR languages"""
        try:
            return pytesseract.get_languages()
        except Exception as e:
            logger.error(f"Failed to get supported languages: {str(e)}")
            return ['eng']  # Default to English
    
    def is_ocr_available(self) -> bool:
        """Check if OCR service is available"""
        try:
            # Test with a simple image
            test_image = Image.new('RGB', (100, 100), color='white')
            pytesseract.image_to_string(test_image)
            return True
        except Exception as e:
            logger.error(f"OCR service not available: {str(e)}")
            return False
