"""
Test script for IngredientSpy application
"""

import requests
import json
import time

def test_api_health():
    """Test API health endpoint"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ API Health Check: PASSED")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ API Health Check: FAILED (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ API Health Check: FAILED (Error: {e})")
        return False

def test_text_analysis():
    """Test text analysis endpoint"""
    try:
        payload = {
            "text": "Water, Sodium Lauryl Sulfate, Glycerin, Coconut Oil, Neem Extract",
            "product_type": "toothpaste"
        }
        
        response = requests.post(
            "http://localhost:8000/api/analyze/text",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Text Analysis: PASSED")
            print(f"   Total Ingredients: {result['summary']['total_ingredients']}")
            print(f"   Safety Score: {result['summary']['overall_safety_score']:.2f}")
            print(f"   Compliance: {result['summary']['regulatory_compliance']}")
            return True
        else:
            print(f"❌ Text Analysis: FAILED (Status: {response.status_code})")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Text Analysis: FAILED (Error: {e})")
        return False

def test_ingredient_search():
    """Test ingredient search endpoint"""
    try:
        response = requests.get(
            "http://localhost:8000/api/ingredients/search",
            params={"query": "sodium", "limit": 5},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Ingredient Search: PASSED")
            print(f"   Found {len(result.get('ingredients', []))} ingredients")
            return True
        else:
            print(f"❌ Ingredient Search: FAILED (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Ingredient Search: FAILED (Error: {e})")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing IngredientSpy Application")
    print("=" * 50)
    
    # Wait for API to be ready
    print("⏳ Waiting for API to be ready...")
    time.sleep(2)
    
    # Run tests
    tests = [
        ("API Health Check", test_api_health),
        ("Text Analysis", test_text_analysis),
        ("Ingredient Search", test_ingredient_search)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        if test_func():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Application is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the logs above for details.")
    
    print("\n💡 To start the frontend, run: python start_frontend.py")
    print("🌐 Then open: http://localhost:8501")

if __name__ == "__main__":
    main()
