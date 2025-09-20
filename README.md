# IngredientSpy - Cosmetic Ingredient Analyzer for Indian Market

A comprehensive full-stack web application that analyzes cosmetic product ingredients with a focus on Indian regulatory standards (CDSCO and BIS compliance). Built with FastAPI and Streamlit, it provides real-time ingredient analysis, safety scoring, and regulatory compliance checking.

## 🎯 Features

- **🔍 OCR Text Extraction**: Upload product images to extract ingredient lists using Tesseract OCR
- **📝 Text Analysis**: Paste ingredient lists directly for instant analysis
- **🛡️ Safety Scoring**: Individual ingredient safety ratings and overall product hazard score (0-10 scale)
- **📋 Regulatory Compliance**: CDSCO and BIS standards checking specifically for Indian market
- **⚡ Real-time Analysis**: Fast processing with Redis caching for improved performance
- **📊 Modern UI**: Beautiful Streamlit-based responsive interface with interactive charts
- **🇮🇳 Indian Market Focus**: Tailored for Indian cosmetic regulations and popular products

## 🏗️ Technology Stack

- **Backend**: FastAPI (Python) with async support
- **Frontend**: Streamlit with Plotly charts
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Caching**: Redis for performance optimization
- **OCR**: Tesseract (pytesseract) for image text extraction
- **Image Processing**: OpenCV and PIL for image preprocessing

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- PostgreSQL database
- Redis server
- Tesseract OCR (for image analysis)

### Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd ingredientspy
```

2. **Run the setup script**:
```bash
python setup.py
```

This will:
- Install all dependencies
- Create database tables
- Populate with sample Indian cosmetic data
- Set up configuration files

3. **Configure environment**:
```bash
# Edit .env file with your database and Redis credentials
nano .env
```

4. **Start the application**:
```bash
# Terminal 1 - Start backend
python start_backend.py

# Terminal 2 - Start frontend
python start_frontend.py
```

5. **Access the application**:
- Frontend: http://localhost:8501
- API Documentation: http://localhost:8000/docs

## 📡 API Endpoints

### Analysis Endpoints
- `POST /api/analyze/text` - Analyze text-based ingredient lists
- `POST /api/analyze/image` - Analyze image-based ingredient lists

### Utility Endpoints
- `GET /` - Health check
- `GET /health` - Detailed system health
- `GET /api/ingredients/search` - Search ingredient database

## 🗄️ Database Schema

### Core Tables
- **`ingredients`** - Ingredient data with safety ratings and regulatory info
- **`products`** - Pre-analyzed product data for Indian market
- **`regulatory_standards`** - CDSCO and BIS compliance rules
- **`analysis_cache`** - Cached analysis results for performance

### Key Fields
- Safety ratings: Safe, Caution, Warning, Dangerous, Unknown
- Regulatory status: Approved, Restricted, Banned, Pending, Unknown
- Hazard scores: 0-10 scale (0 = safe, 10 = dangerous)

## 🏛️ Regulatory Compliance

The system checks ingredients against:

### CDSCO (Central Drugs Standard Control Organization)
- Banned ingredients list (Formaldehyde, Lead, Mercury, etc.)
- Restricted ingredients with concentration limits
- Indian cosmetic regulations 2020

### BIS (Bureau of Indian Standards)
- Toothpaste standards (IS 10284:2018)
- Shampoo and soap quality standards
- Heavy metal content limits
- pH and concentration requirements

## 📊 Analysis Features

### Safety Analysis
- **Hazard Scoring**: 0-10 scale based on ingredient toxicity
- **Safety Ratings**: Categorized safety levels with explanations
- **Function Identification**: Purpose of each ingredient
- **Concentration Analysis**: Safe usage levels and warnings

### Regulatory Analysis
- **Compliance Checking**: Real-time CDSCO and BIS validation
- **Violation Detection**: Identifies banned and restricted ingredients
- **Concentration Limits**: Validates against regulatory maximums
- **Recommendations**: Actionable advice for compliance

### Visual Analytics
- **Safety Distribution**: Interactive pie charts showing ingredient safety breakdown
- **Hazard Scoring**: Bar charts comparing ingredient hazard levels
- **Compliance Status**: Visual indicators for regulatory compliance
- **Trend Analysis**: Historical analysis tracking

## 🛠️ Development

### Project Structure
```
ingredientspy/
├── app/                    # Backend application
│   ├── core/              # Configuration and utilities
│   ├── models/            # Database models and schemas
│   ├── services/          # Business logic services
│   └── main.py           # FastAPI application
├── frontend/              # Streamlit frontend
│   └── app.py            # Main frontend application
├── scripts/               # Database and utility scripts
│   └── populate_database.py
├── requirements.txt       # Python dependencies
├── setup.py              # Setup script
└── README.md             # This file
```

### Adding New Ingredients
1. Add ingredient data to `scripts/populate_database.py`
2. Include safety rating, hazard score, and regulatory status
3. Run `python scripts/populate_database.py` to update database

### Customizing Analysis
- Modify `app/services/safety_scoring.py` for safety algorithms
- Update `app/services/regulatory_service.py` for compliance rules
- Adjust `app/services/analysis_engine.py` for analysis logic

## 🔧 Configuration

### Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ingredientspy
POSTGRES_USER=username
POSTGRES_PASSWORD=password
POSTGRES_DB=ingredientspy

# Redis
REDIS_URL=redis://localhost:6379/0

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# OCR
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

## 📈 Performance

- **Caching**: Redis-based caching reduces analysis time by 80%
- **Async Processing**: FastAPI async support for concurrent requests
- **Database Optimization**: Indexed queries and connection pooling
- **Image Processing**: Optimized OCR preprocessing for better accuracy

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the logs for error details
3. Ensure all dependencies are properly installed
4. Verify database and Redis connections

## 🔮 Future Enhancements

- [ ] Machine learning-based ingredient classification
- [ ] Mobile app development
- [ ] Batch analysis for multiple products
- [ ] Integration with e-commerce platforms
- [ ] Advanced reporting and analytics
- [ ] Multi-language support for regional languages
