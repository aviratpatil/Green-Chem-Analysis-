"""
IngredientSpy - Streamlit Frontend
Cosmetic Ingredient Analyzer for Indian Market
"""

import streamlit as st
import requests
import json
import time
from typing import Dict, Any, List
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="IngredientSpy - Cosmetic Ingredient Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"

class IngredientSpyApp:
    """Main Streamlit application class"""
    
    def __init__(self):
        """Initialize the application"""
        self.api_base_url = API_BASE_URL
        
    def run(self):
        """Run the main application"""
        # Header
        st.title("🔍 IngredientSpy")
        st.markdown("### Cosmetic Ingredient Analyzer for Indian Market")
        st.markdown("Analyze cosmetic products for safety and regulatory compliance with CDSCO and BIS standards.")
        
        # Sidebar
        self.render_sidebar()
        
        # Main content
        tab1, tab2, tab3, tab4 = st.tabs(["📝 Text Analysis", "📷 Image Analysis", "📊 Database Search", "ℹ️ About"])
        
        with tab1:
            self.render_text_analysis()
        
        with tab2:
            self.render_image_analysis()
        
        with tab3:
            self.render_database_search()
        
        with tab4:
            self.render_about()
    
    def render_sidebar(self):
        """Render the sidebar"""
        st.sidebar.title("Settings")
        
        # API Status
        if self.check_api_status():
            st.sidebar.success("✅ API Connected")
        else:
            st.sidebar.error("❌ API Disconnected")
        
        # Product Type Selection
        st.sidebar.subheader("Product Type")
        self.product_type = st.sidebar.selectbox(
            "Select product type:",
            ["toothpaste", "shampoo", "soap"],
            help="Choose the type of cosmetic product you're analyzing"
        )
        
        # Analysis Options
        st.sidebar.subheader("Analysis Options")
        self.include_regulatory = st.sidebar.checkbox(
            "Include Regulatory Analysis", 
            value=True,
            help="Check CDSCO and BIS compliance"
        )
        
        self.include_safety = st.sidebar.checkbox(
            "Include Safety Analysis", 
            value=True,
            help="Calculate safety scores and hazard ratings"
        )
        
        # Quick Stats
        st.sidebar.subheader("Quick Stats")
        if 'analysis_history' in st.session_state:
            total_analyses = len(st.session_state.analysis_history)
            st.sidebar.metric("Total Analyses", total_analyses)
        else:
            st.sidebar.metric("Total Analyses", 0)
    
    def render_text_analysis(self):
        """Render text analysis tab"""
        st.header("📝 Text Analysis")
        st.markdown("Paste the ingredient list from your cosmetic product below:")
        
        # Text input
        ingredient_text = st.text_area(
            "Ingredient List:",
            placeholder="Enter ingredients separated by commas, semicolons, or new lines...",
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
                result = self.analyze_text(ingredient_text)
                if result:
                    self.display_analysis_result(result)
                    self.save_to_history(result)
        elif analyze_btn and not ingredient_text.strip():
            st.warning("Please enter ingredient text to analyze.")
    
    def render_image_analysis(self):
        """Render image analysis tab"""
        st.header("📷 Image Analysis")
        st.markdown("Upload an image of your cosmetic product's ingredient list:")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=['png', 'jpg', 'jpeg'],
            help="Upload a clear image of the ingredient list from your product"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
            
            # Analysis button
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                analyze_img_btn = st.button("🔍 Analyze Image", type="primary")
            
            with col2:
                if st.button("🗑️ Remove Image"):
                    st.rerun()
            
            # Perform analysis
            if analyze_img_btn:
                with st.spinner("Processing image and analyzing ingredients..."):
                    result = self.analyze_image(uploaded_file)
                    if result:
                        self.display_analysis_result(result)
                        self.save_to_history(result)
    
    def render_database_search(self):
        """Render database search tab"""
        st.header("📊 Database Search")
        st.markdown("Search for specific ingredients in our database:")
        
        # Search input
        search_query = st.text_input(
            "Search Ingredients:",
            placeholder="Enter ingredient name to search...",
            help="Search for ingredients by name, function, or safety rating"
        )
        
        # Search filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            safety_filter = st.selectbox(
                "Safety Rating:",
                ["All", "Safe", "Caution", "Warning", "Dangerous", "Unknown"]
            )
        
        with col2:
            regulatory_filter = st.selectbox(
                "Regulatory Status:",
                ["All", "Approved", "Restricted", "Banned", "Pending", "Unknown"]
            )
        
        with col3:
            limit = st.slider("Results Limit:", 5, 50, 10)
        
        # Search button
        if st.button("🔍 Search Database"):
            if search_query.strip():
                with st.spinner("Searching database..."):
                    results = self.search_database(search_query, safety_filter, regulatory_filter, limit)
                    if results:
                        self.display_search_results(results)
            else:
                st.warning("Please enter a search query.")
    
    def render_about(self):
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
            - **OCR Text Extraction**: Extract ingredient lists from product images
            - **Safety Analysis**: Calculate hazard scores and safety ratings
            - **Regulatory Compliance**: Check CDSCO and BIS standards
            - **Indian Market Focus**: Tailored for Indian cosmetic regulations
            - **Real-time Analysis**: Fast processing with caching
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
        - **Database**: PostgreSQL
        - **OCR**: Tesseract
        - **Caching**: Redis
        """)
    
    def check_api_status(self) -> bool:
        """Check if API is available"""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Analyze text input"""
        try:
            payload = {
                "text": text,
                "product_type": self.product_type
            }
            
            response = requests.post(
                f"{self.api_base_url}/api/analyze/text",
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
    
    def analyze_image(self, file) -> Dict[str, Any]:
        """Analyze image input"""
        try:
            files = {"file": (file.name, file.getvalue(), file.type)}
            data = {"product_type": self.product_type}
            
            response = requests.post(
                f"{self.api_base_url}/api/analyze/image",
                files=files,
                data=data,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Image analysis failed: {response.text}")
                return None
                
        except Exception as e:
            st.error(f"Error analyzing image: {str(e)}")
            return None
    
    def search_database(self, query: str, safety_filter: str, regulatory_filter: str, limit: int) -> List[Dict[str, Any]]:
        """Search ingredient database"""
        try:
            params = {
                "query": query,
                "limit": limit
            }
            
            response = requests.get(
                f"{self.api_base_url}/api/ingredients/search",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json().get("ingredients", [])
            else:
                st.error(f"Search failed: {response.text}")
                return []
                
        except Exception as e:
            st.error(f"Error searching database: {str(e)}")
            return []
    
    def display_analysis_result(self, result: Dict[str, Any]):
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
            self.display_compliance_report(result['hazard_and_compliance_report'])
    
    def display_compliance_report(self, report: Dict[str, Any]):
        """Display compliance report"""
        st.subheader("📋 Compliance Report")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Overall Hazard Score", f"{report['overall_hazard_score']:.1f}/10")
            st.metric("Safety Level", report['safety_level'])
        
        with col2:
            st.metric("Compliance Status", report['compliance_status'])
        
        # Violations and warnings
        if report['cdsco_violations']:
            st.error("🚨 CDSCO Violations:")
            for violation in report['cdsco_violations']:
                st.write(f"- {violation}")
        
        if report['bis_violations']:
            st.error("🚨 BIS Violations:")
            for violation in report['bis_violations']:
                st.write(f"- {violation}")
        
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
    
    def display_search_results(self, results: List[Dict[str, Any]]):
        """Display search results"""
        st.subheader(f"🔍 Search Results ({len(results)} found)")
        
        for result in results:
            with st.expander(f"{result['name']} - {result['safety_rating']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Function:** {result.get('function', 'N/A')}")
                    st.write(f"**Safety Rating:** {result['safety_rating']}")
                    st.write(f"**Regulatory Status:** {result['regulatory_status']}")
                
                with col2:
                    if result.get('description'):
                        st.write(f"**Description:** {result['description']}")
    
    def save_to_history(self, result: Dict[str, Any]):
        """Save analysis to session history"""
        if 'analysis_history' not in st.session_state:
            st.session_state.analysis_history = []
        
        history_item = {
            'timestamp': datetime.now().isoformat(),
            'product_type': result.get('product_type'),
            'total_ingredients': result['summary']['total_ingredients'],
            'safety_score': result['summary']['overall_safety_score'],
            'compliance': result['summary']['regulatory_compliance']
        }
        
        st.session_state.analysis_history.append(history_item)
        
        # Keep only last 10 analyses
        if len(st.session_state.analysis_history) > 10:
            st.session_state.analysis_history = st.session_state.analysis_history[-10:]

def main():
    """Main function"""
    app = IngredientSpyApp()
    app.run()

if __name__ == "__main__":
    main()
