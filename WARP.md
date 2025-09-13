# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is an AI-powered crop yield prediction system developed for the Government of Odisha's Electronics & IT Department. It's a Flask-based REST API with a web frontend that uses machine learning (Random Forest) to predict crop yields and provide farming recommendations for 6 crops across 10 districts in Odisha.

## Common Development Commands

### Environment Setup
```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Start the Flask API server (from project root)
cd api && python app.py

# Alternative: Use the startup script
python start_system.py

# The API will be available at http://localhost:5000
# Open frontend/index.html in browser for the web interface
```

### Testing
```bash
# Run all tests
pytest tests/ -v

# Run specific test files
pytest tests/test_model.py -v

# Run tests with coverage
pytest tests/ -v --cov=models --cov=data --cov=api
```

### Model Management
```bash
# Train a new model (from Python shell)
from models.crop_yield_model import train_and_save_model
model_path = train_and_save_model(data_size=5000, model_type='random_forest')

# Test model prediction
python models/crop_yield_model.py
```

### API Testing
```bash
# Health check
curl -X GET http://localhost:5000/health

# Get sample data
curl -X GET http://localhost:5000/sample-data

# Make prediction
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d @sample_input.json

# Get recommendations
curl -X POST http://localhost:5000/recommendations \
  -H "Content-Type: application/json" \
  -d @sample_input.json
```

### Linting and Code Quality
```bash
# Format code (install black first: pip install black)
black models/ data/ api/ tests/

# Check code style (install flake8 first: pip install flake8)
flake8 models/ data/ api/ tests/ --max-line-length=100
```

## Architecture Overview

### High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │────│   Flask API     │────│   ML Models     │
│   (HTML/JS)     │    │   (app.py)      │    │   (Random       │
│                 │    │                 │    │   Forest)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                │
                       ┌─────────────────┐
                       │   Data Layer    │
                       │   (Preprocessor │
                       │   & Samples)    │
                       └─────────────────┘
```

### Core Components

#### 1. API Layer (`api/app.py`)
- **Flask REST API** with CORS enabled for frontend integration
- **Global model instance** loaded at startup with automatic training fallback
- **Comprehensive error handling** with structured JSON responses
- **Key endpoints**: `/predict`, `/recommendations`, `/health`, `/model-info`

#### 2. ML Model Layer (`models/crop_yield_model.py`)
- **CropYieldPredictor class** - main prediction engine
- **Random Forest Regressor** (100 trees, max_depth=10, 5-fold cross-validation)
- **Feature importance analysis** and confidence scoring
- **Recommendation engine** based on agronomic rules and input analysis
- **Model persistence** using joblib for save/load functionality

#### 3. Data Processing (`data/preprocessor.py`)
- **AgriculturalDataProcessor** - handles all data preprocessing
- **Feature engineering**: categorical encoding (crop, district, seed quality), numerical scaling, binary features
- **Synthetic data generation** for training (realistic crop yield relationships)
- **Input validation and transformation** for predictions

#### 4. Frontend (`frontend/index.html`)
- **Single-page web application** with responsive design
- **Form-based input** for farm parameters
- **Real-time API communication** with prediction results and recommendations
- **Mobile-friendly interface** with CSS Grid layout

### Data Flow Architecture

```
Input Data → Data Processor → Feature Engineering → ML Model → Predictions
     │              │               │                  │           │
     │              │               │                  │           └─→ Recommendations
     │              │               │                  │
     │              │               │                  └─→ Confidence Scoring
     │              │               │
     │              │               └─→ Scaled Features (StandardScaler)
     │              │
     │              └─→ Categorical Encoding (LabelEncoder)
     │
     └─→ Input Validation
```

### Model Training Pipeline

1. **Sample Data Generation**: Creates realistic synthetic agricultural data
2. **Data Preprocessing**: Encodes categoricals, scales numericals, handles missing values
3. **Train/Validation Split**: 80/20 split with stratification
4. **Model Training**: Random Forest with hyperparameters optimized for agricultural data
5. **Cross-Validation**: 5-fold CV for robust performance estimation
6. **Model Persistence**: Saves model + preprocessor for reuse

### Key Features

#### Supported Agriculture Data
- **Crops**: Rice, Wheat, Maize, Sugarcane, Cotton, Groundnut
- **Districts**: 10 major Odisha districts (Cuttack, Khorda, Puri, etc.)
- **Weather Features**: Temperature, rainfall, humidity, sunshine hours
- **Soil Features**: pH, NPK levels, organic matter
- **Farming Practices**: Irrigation frequency, fertilizer/pesticide usage, seed quality

#### Prediction Capabilities
- **Yield Prediction**: kg/hectare with confidence scoring
- **Feature Importance**: Model interpretability through feature ranking
- **Recommendation Engine**: Category-wise suggestions (irrigation, fertilization, pest management, general)

#### API Design Patterns
- **Consistent Response Format**: All endpoints return structured JSON with status/data/error
- **Input Validation**: Required field checking and type validation
- **Error Handling**: Graceful degradation with descriptive error messages
- **Health Monitoring**: Model status and performance metrics endpoints

## Development Guidelines

### Code Organization
- **Modular Design**: Clear separation between API, ML, data processing, and frontend
- **Single Responsibility**: Each module has a focused purpose
- **Dependency Injection**: Models and processors are injected into API layer
- **Configuration Management**: All hyperparameters and settings centralized

### Testing Strategy
- **Unit Tests**: Individual component testing (data processor, model, API endpoints)
- **Integration Tests**: End-to-end API testing with real data flows
- **Model Validation**: Performance metrics testing and prediction accuracy
- **Error Scenario Testing**: Invalid inputs, missing models, server failures

### Performance Considerations
- **Model Caching**: Global model instance to avoid reloading
- **Lazy Loading**: Model training only when needed
- **Memory Management**: Efficient data processing with pandas/numpy
- **Response Times**: ~50-100ms prediction times for real-time use

### File Structure Patterns
```
api/          - REST API endpoints and Flask application
models/       - ML models and prediction logic  
data/         - Data preprocessing and sample generation
tests/        - Comprehensive test suites
frontend/     - Web interface files
docs/         - API documentation and guides
```

This system follows agricultural domain patterns where weather, soil, and management practices are the primary yield drivers, implemented through a scalable ML pipeline designed for production deployment.