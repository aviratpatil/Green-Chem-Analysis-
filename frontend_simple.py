"""
Simplified Streamlit Frontend for IngredientSpy
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="IngredientSpy - Cosmetic Ingredient Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"

def main():
    """Main application function"""
    
    # Header
    st.title("🔍 IngredientSpy")
    st.markdown("### Cosmetic Ingredient Analyzer for Indian Market")
    st.markdown("Analyze cosmetic products for safety and regulatory compliance with CDSCO and BIS standards.")
    
    # Sidebar
    with st.sidebar:
        st.title("Settings")
        
        # API Status
        if check_api_status():
            st.success("✅ API Connected")
        else:
            st.error("❌ API Disconnected")
        
        # Product Type Selection
        st.subheader("Product Type")
        product_type = st.selectbox(
            "Select product type:",
            ["toothpaste", "shampoo", "soap"],
            help="Choose the type of cosmetic product you're analyzing"
        )
        
        # Quick Stats
        st.subheader("Quick Stats")
        if 'analysis_history' in st.session_state:
            total_analyses = len(st.session_state.analysis_history)
            st.metric("Total Analyses", total_analyses)
        else:
            st.metric("Total Analyses", 0)
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📝 Text Analysis", "🦷 Toothpaste Search", "🔍 Ingredient Search", "📊 Analysis History", "ℹ️ About"])
    
    with tab1:
        render_text_analysis(product_type)
    
    with tab2:
        render_toothpaste_search()
    
    with tab3:
        render_ingredient_search()
    
    with tab4:
        render_analysis_history()
    
    with tab5:
        render_about()

def check_api_status():
    """Check if API is available"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def render_text_analysis(product_type):
    """Render text analysis tab"""
    st.header("📝 Text Analysis")
    st.markdown("Paste the ingredient list from your cosmetic product below:")
    
    # Text input
    ingredient_text = st.text_area(
        "Ingredient List:",
        placeholder="Enter ingredients separated by commas, semicolons, or new lines...\n\nExample:\nWater, Sodium Lauryl Sulfate, Glycerin, Coconut Oil, Neem Extract",
        height=200,
        help="You can paste ingredient lists from product labels, websites, or any text source"
    )
    
    # Analysis button
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        analyze_btn = st.button("🔍 Analyze Ingredients", type="primary")
    
    with col2:
        if st.button("📋 Clear"):
            st.rerun()
    
    # Perform analysis
    if analyze_btn and ingredient_text.strip():
        with st.spinner("Analyzing ingredients..."):
            result = analyze_text_api(ingredient_text, product_type)
            if result:
                display_analysis_result(result)
                save_to_history(result)
    elif analyze_btn and not ingredient_text.strip():
        st.warning("Please enter ingredient text to analyze.")

def render_toothpaste_search():
    """Render toothpaste search tab"""
    st.header("🦷 Toothpaste Product Search")
    st.markdown("Search and analyze popular toothpaste products from Indian and international brands:")
    
    # Search filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        search_query = st.text_input(
            "Search Products:",
            placeholder="Enter product name, brand, or description...",
            help="Search for toothpaste products by name, brand, or description"
        )
    
    with col2:
        # Get available brands
        try:
            brands_response = requests.get(f"{API_BASE_URL}/api/toothpaste/brands", timeout=5)
            if brands_response.status_code == 200:
                brands = ["All"] + brands_response.json()['brands']
            else:
                brands = ["All", "Colgate", "Patanjali", "Pepsodent", "Sensodyne", "Close Up", "Dabur", "Himalaya", "Vicco", "Meswak", "Aquafresh", "Oral-B", "Crest"]
        except:
            brands = ["All", "Colgate", "Patanjali", "Pepsodent", "Sensodyne", "Close Up", "Dabur", "Himalaya", "Vicco", "Meswak", "Aquafresh", "Oral-B", "Crest"]
        
        selected_brand = st.selectbox("Filter by Brand:", brands)
    
    with col3:
        # Get available categories
        try:
            categories_response = requests.get(f"{API_BASE_URL}/api/toothpaste/categories", timeout=5)
            if categories_response.status_code == 200:
                categories = ["All"] + categories_response.json()['categories']
            else:
                categories = ["All", "Whitening", "Sensitive", "Ayurvedic", "Complete Care", "Gel", "Fresh Breath", "Antibacterial"]
        except:
            categories = ["All", "Whitening", "Sensitive", "Ayurvedic", "Complete Care", "Gel", "Fresh Breath", "Antibacterial"]
        
        selected_category = st.selectbox("Filter by Category:", categories)
    
    # Search button
    if st.button("🔍 Search Toothpaste Products"):
        with st.spinner("Searching toothpaste products..."):
            results = search_toothpaste_products_api(search_query, selected_brand, selected_category)
            if results:
                display_toothpaste_search_results(results)
    
    # Quick access buttons
    st.subheader("🚀 Quick Access")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🏆 Popular Brands"):
            with st.spinner("Loading popular brands..."):
                results = search_toothpaste_products_api("", "", "", 12)
                if results:
                    display_toothpaste_search_results(results)
    
    with col2:
        if st.button("🌿 Ayurvedic"):
            with st.spinner("Loading ayurvedic products..."):
                results = search_toothpaste_products_api("", "", "Ayurvedic", 10)
                if results:
                    display_toothpaste_search_results(results)
    
    with col3:
        if st.button("✨ Whitening"):
            with st.spinner("Loading whitening products..."):
                results = search_toothpaste_products_api("", "", "Whitening", 10)
                if results:
                    display_toothpaste_search_results(results)
    
    with col4:
        if st.button("🦷 Sensitive"):
            with st.spinner("Loading sensitive products..."):
                results = search_toothpaste_products_api("", "", "Sensitive", 10)
                if results:
                    display_toothpaste_search_results(results)

def render_ingredient_search():
    """Render ingredient search tab"""
    st.header("🔍 Ingredient Search")
    st.markdown("Search for specific ingredients in our database:")
    
    # Search input
    search_query = st.text_input(
        "Search Ingredients:",
        placeholder="Enter ingredient name to search...",
        help="Search for ingredients by name, function, or safety rating"
    )
    
    # Search button
    if st.button("🔍 Search Database"):
        if search_query.strip():
            with st.spinner("Searching database..."):
                results = search_ingredients_api(search_query)
                if results:
                    display_search_results(results)
        else:
            st.warning("Please enter a search query.")

def render_analysis_history():
    """Render analysis history tab"""
    st.header("📊 Analysis History")
    
    if 'analysis_history' not in st.session_state or not st.session_state.analysis_history:
        st.info("No analysis history yet. Start by analyzing some ingredients!")
        return
    
    # Display history
    history_df = pd.DataFrame(st.session_state.analysis_history)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Analyses", len(history_df))
    
    with col2:
        avg_safety = history_df['safety_score'].mean()
        st.metric("Avg Safety Score", f"{avg_safety:.1f}/10")
    
    with col3:
        compliant_count = history_df['compliance'].sum()
        st.metric("Compliant Products", f"{compliant_count}/{len(history_df)}")
    
    with col4:
        if len(history_df) > 0:
            latest = history_df.iloc[-1]['timestamp']
            st.metric("Latest Analysis", latest.split('T')[0])
    
    # History table
    st.subheader("Analysis History")
    st.dataframe(history_df, use_container_width=True)
    
    # Clear history button
    if st.button("🗑️ Clear History"):
        st.session_state.analysis_history = []
        st.rerun()

def render_about():
    """Render about tab"""
    st.header("ℹ️ About IngredientSpy")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Purpose")
        st.markdown("""
        IngredientSpy is a comprehensive cosmetic ingredient analyzer designed specifically for the Indian market. 
        It helps consumers and professionals understand the safety and regulatory compliance of cosmetic products.
        """)
        
        st.subheader("🔬 Features")
        st.markdown("""
        - **Text Analysis**: Paste ingredient lists for instant analysis
        - **Safety Analysis**: Calculate hazard scores and safety ratings
        - **Regulatory Compliance**: Check CDSCO and BIS standards
        - **Indian Market Focus**: Tailored for Indian cosmetic regulations
        - **Real-time Analysis**: Fast processing with instant results
        """)
    
    with col2:
        st.subheader("📋 Supported Products")
        st.markdown("""
        - **Toothpaste**: Oral care products and whitening agents
        - **Shampoo**: Hair care products and cleansing agents
        - **Soap**: Personal care and cleansing products
        """)
        
        st.subheader("🏛️ Regulatory Standards")
        st.markdown("""
        - **CDSCO**: Central Drugs Standard Control Organization
        - **BIS**: Bureau of Indian Standards
        - **Indian Cosmetic Regulations**: Local compliance requirements
        """)
    
    st.subheader("🛠️ Technology Stack")
    st.markdown("""
    - **Backend**: FastAPI (Python)
    - **Frontend**: Streamlit
    - **Analysis**: Custom safety scoring algorithms
    - **Regulatory**: CDSCO and BIS compliance checking
    """)

def analyze_text_api(text: str, product_type: str):
    """Analyze text using API"""
    try:
        payload = {
            "text": text,
            "product_type": product_type
        }
        
        response = requests.post(
            f"{API_BASE_URL}/api/analyze/text",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Analysis failed: {response.text}")
            return None
            
    except Exception as e:
        st.error(f"Error analyzing text: {str(e)}")
        return None

def search_toothpaste_products_api(query: str, brand: str, category: str, limit: int = 20):
    """Search toothpaste products using API"""
    try:
        params = {
            "query": query,
            "brand": brand if brand != "All" else "",
            "category": category if category != "All" else "",
            "limit": limit
        }
        
        response = requests.get(
            f"{API_BASE_URL}/api/toothpaste/search",
            params=params,
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Search failed: {response.text}")
            return None
            
    except Exception as e:
        st.error(f"Error searching toothpaste products: {str(e)}")
        return None

def analyze_toothpaste_product_api(product_name: str):
    """Analyze a specific toothpaste product using API"""
    try:
        payload = {"product_name": product_name}
        
        response = requests.post(
            f"{API_BASE_URL}/api/toothpaste/analyze",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                return result
            else:
                st.error(f"Analysis failed: {result.get('error', 'Unknown error')}")
                return None
        else:
            st.error(f"Analysis failed with status {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        st.error(f"Error analyzing toothpaste product: {str(e)}")
        return None

def search_ingredients_api(query: str):
    """Search ingredients using API"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/ingredients/search",
            params={"query": query, "limit": 10},
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Search failed: {response.text}")
            return None
            
    except Exception as e:
        st.error(f"Error searching ingredients: {str(e)}")
        return None

def display_analysis_result(result: dict):
    """Display analysis results"""
    if not result.get('success'):
        st.error("Analysis failed")
        return
    
    # Summary metrics
    st.subheader("📊 Analysis Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Ingredients", result['summary']['total_ingredients'])
    
    with col2:
        st.metric("Overall Safety Score", f"{result['summary']['overall_safety_score']:.1f}/10")
    
    with col3:
        compliance_status = "✅ Compliant" if result['summary']['regulatory_compliance'] else "❌ Non-compliant"
        st.metric("Regulatory Status", compliance_status)
    
    with col4:
        st.metric("Processing Time", f"{result.get('processing_time_ms', 0):.0f}ms")
    
    # Safety breakdown
    st.subheader("🛡️ Safety Breakdown")
    
    safety_data = {
        'Safe': result['summary']['safe_ingredients'],
        'Caution': result['summary']['caution_ingredients'],
        'Warning': result['summary']['warning_ingredients'],
        'Dangerous': result['summary']['dangerous_ingredients'],
        'Unknown': result['summary']['unknown_ingredients']
    }
    
    # Create pie chart
    fig = px.pie(
        values=list(safety_data.values()),
        names=list(safety_data.keys()),
        title="Ingredient Safety Distribution",
        color_discrete_map={
            'Safe': '#2E8B57',
            'Caution': '#FFD700',
            'Warning': '#FF8C00',
            'Dangerous': '#DC143C',
            'Unknown': '#808080'
        }
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed ingredient list
    st.subheader("🧪 Ingredient Details")
    
    # Create DataFrame for ingredients
    ingredients_df = pd.DataFrame([
        {
            'Ingredient': ing['name'],
            'Safety Rating': ing['safety_rating'],
            'Hazard Score': ing['hazard_score'],
            'Function': ing.get('function', 'N/A'),
            'Regulatory Status': ing['regulatory_status'],
            'Warnings': ', '.join(ing.get('warnings', []))
        }
        for ing in result['ingredients']
    ])
    
    st.dataframe(ingredients_df, use_container_width=True)
    
    # Hazard and compliance report
    if 'hazard_and_compliance_report' in result:
        display_compliance_report(result['hazard_and_compliance_report'])

def display_compliance_report(report: dict):
    """Display compliance report"""
    st.subheader("📋 Compliance Report")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Overall Hazard Score", f"{report['overall_hazard_score']:.1f}/10")
        st.metric("Safety Level", report['safety_level'])
    
    with col2:
        st.metric("Compliance Status", report['compliance_status'])
    
    # Violations and warnings
    if report['banned_ingredients']:
        st.error("🚫 Banned Ingredients:")
        for ingredient in report['banned_ingredients']:
            st.write(f"- {ingredient}")
    
    if report['restricted_ingredients']:
        st.warning("⚠️ Restricted Ingredients:")
        for ingredient in report['restricted_ingredients']:
            st.write(f"- {ingredient}")
    
    # Recommendations
    if report['recommendations']:
        st.info("💡 Recommendations:")
        for recommendation in report['recommendations']:
            st.write(f"- {recommendation}")

def display_toothpaste_search_results(results: dict):
    """Display toothpaste search results"""
    products = results.get('products', [])
    total_found = results.get('total_found', 0)
    
    st.subheader(f"🦷 Toothpaste Products Found ({len(products)} of {total_found})")
    
    if not products:
        st.info("No toothpaste products found matching your criteria.")
        return
    
    # Display products in a grid
    for i in range(0, len(products), 2):
        col1, col2 = st.columns(2)
        
        for j, col in enumerate([col1, col2]):
            if i + j < len(products):
                product = products[i + j]
                
                with col:
                    with st.container():
                        # Check if product has pre-computed analysis
                        product_key = product['name'].lower()
                        has_instant_analysis = product_key in ['colgate total advanced whitening', 'colgate total 12', 'patanjali dant kanti', 'sensodyne repair and protect', 'pepsodent complete care', 'close up red hot', 'dabur red paste']
                        
                        # Product header with instant analysis indicator
                        if has_instant_analysis:
                            st.markdown(f"**{product['name']}** ⚡")
                            st.markdown("🟢 *Instant Analysis Available*")
                        else:
                            st.markdown(f"**{product['name']}**")
                        
                        st.markdown(f"*{product['brand']} - {product['category']}*")
                        st.markdown(f"💰 {product['price_range']}")
                        st.markdown(f"📝 {product['description']}")
                        
                        # Analyze button
                        button_text = f"⚡ Instant Analyze {product['name']}" if has_instant_analysis else f"🔍 Analyze {product['name']}"
                        if st.button(button_text, key=f"analyze_{i+j}"):
                            # Convert product name to lowercase for API call
                            product_key = product['name'].lower()
                            
                            # Show instant analysis for pre-computed products
                            with st.spinner("⚡ Instant Analysis..."):
                                analysis_result = analyze_toothpaste_product_api(product_key)
                                if analysis_result:
                                    # Show success message for instant analysis
                                    st.success(f"✅ Instant analysis complete for {product['name']}!")
                                    display_toothpaste_analysis_result(analysis_result)
                                    save_to_history(analysis_result)
                                else:
                                    st.error(f"Failed to analyze {product['name']}. Please try again.")
                        
                        st.divider()

def display_toothpaste_analysis_result(result: dict):
    """Display toothpaste analysis results"""
    if not result.get('success'):
        st.error("Analysis failed")
        return
    
    # Product info
    product_info = result.get('product_info', {})
    st.subheader(f"🦷 {product_info.get('name', 'Unknown Product')}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"**Brand:** {product_info.get('brand', 'N/A')}")
    with col2:
        st.markdown(f"**Category:** {product_info.get('category', 'N/A')}")
    with col3:
        st.markdown(f"**Price:** {product_info.get('price_range', 'N/A')}")
    
    st.markdown(f"**Description:** {product_info.get('description', 'N/A')}")
    
    # Summary metrics
    st.subheader("📊 Analysis Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Ingredients", result['summary']['total_ingredients'])
    
    with col2:
        st.metric("Overall Safety Score", f"{result['summary']['overall_safety_score']:.1f}/10")
    
    with col3:
        compliance_status = "✅ Compliant" if result['summary']['regulatory_compliance'] else "❌ Non-compliant"
        st.metric("Regulatory Status", compliance_status)
    
    with col4:
        st.metric("Processing Time", f"{result.get('processing_time_ms', 0):.0f}ms")
    
    # Safety breakdown
    st.subheader("🛡️ Safety Breakdown")
    
    safety_data = {
        'Safe': result['summary']['safe_ingredients'],
        'Caution': result['summary']['caution_ingredients'],
        'Warning': result['summary']['warning_ingredients'],
        'Dangerous': result['summary']['dangerous_ingredients'],
        'Unknown': result['summary']['unknown_ingredients']
    }
    
    # Create pie chart
    fig = px.pie(
        values=list(safety_data.values()),
        names=list(safety_data.keys()),
        title="Ingredient Safety Distribution",
        color_discrete_map={
            'Safe': '#2E8B57',
            'Caution': '#FFD700',
            'Warning': '#FF8C00',
            'Dangerous': '#DC143C',
            'Unknown': '#808080'
        }
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed ingredient list
    st.subheader("🧪 Ingredient Details")
    
    # Create DataFrame for ingredients
    ingredients_df = pd.DataFrame([
        {
            'Ingredient': ing['name'],
            'Safety Rating': ing['safety_rating'],
            'Hazard Score': ing['hazard_score'],
            'Function': ing.get('function', 'N/A'),
            'Regulatory Status': ing['regulatory_status'],
            'Warnings': ', '.join(ing.get('warnings', []))
        }
        for ing in result['ingredients']
    ])
    
    st.dataframe(ingredients_df, use_container_width=True)
    
    # Hazard and compliance report
    if 'hazard_and_compliance_report' in result:
        display_compliance_report(result['hazard_and_compliance_report'])

def display_search_results(results: dict):
    """Display search results"""
    st.subheader(f"🔍 Search Results ({len(results['ingredients'])} found)")
    
    for result in results['ingredients']:
        with st.expander(f"{result['name']} - {result['safety_rating']}"):
            st.write(f"**Function:** {result.get('function', 'N/A')}")
            st.write(f"**Safety Rating:** {result['safety_rating']}")

def save_to_history(result: dict):
    """Save analysis to session history"""
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    
    history_item = {
        'timestamp': result.get('analysis_timestamp', datetime.utcnow().isoformat()),
        'product_type': result.get('product_type'),
        'total_ingredients': result['summary']['total_ingredients'],
        'safety_score': result['summary']['overall_safety_score'],
        'compliance': result['summary']['regulatory_compliance']
    }
    
    st.session_state.analysis_history.append(history_item)
    
    # Keep only last 10 analyses
    if len(st.session_state.analysis_history) > 10:
        st.session_state.analysis_history = st.session_state.analysis_history[-10:]

if __name__ == "__main__":
    main()
