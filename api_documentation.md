# API Documentation

## AI-Powered Crop Yield Prediction API

This document provides detailed information about the REST API endpoints for the crop yield prediction system.

### Base URL
```
http://localhost:5000
```

### Response Format
All API responses follow this structure:
```json
{
  "status": "success|error",
  "data": { ... },
  "error": "error message (if status is error)",
  "message": "additional information"
}
```

---

## Endpoints

### 1. Health Check
**GET** `/health`

Check the API server and model status.

#### Response
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_trained": true,
  "model_type": "random_forest"
}
```

---

### 2. Home/Info
**GET** `/`

Get basic API information and available endpoints.

#### Response
```json
{
  "status": "success",
  "message": "AI-Powered Crop Yield Prediction API is running",
  "version": "1.0.0",
  "endpoints": [
    "/predict",
    "/recommendations", 
    "/model-info",
    "/supported-crops",
    "/supported-districts",
    "/health"
  ]
}
```

---

### 3. Yield Prediction
**POST** `/predict`

Get crop yield prediction based on farm parameters.

#### Request Body
```json
{
  "crop": "Rice",
  "district": "Cuttack", 
  "area_hectares": 2.5,
  "avg_temperature": 28,
  "rainfall_mm": 1200,
  "humidity_percent": 75,
  "sunshine_hours": 6,
  "soil_ph": 6.5,
  "soil_nitrogen": 300,
  "soil_phosphorus": 35,
  "soil_potassium": 200,
  "organic_matter_percent": 2.5,
  "irrigation_frequency": 8,
  "fertilizer_used": 1,
  "pesticide_used": 1,
  "seeds_quality": "High"
}
```

#### Field Descriptions

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `crop` | String | See supported crops | Type of crop to predict |
| `district` | String | See supported districts | District in Odisha |
| `area_hectares` | Float | 0.1 - 100 | Farm area in hectares |
| `avg_temperature` | Float | 15 - 45 | Average temperature in Celsius |
| `rainfall_mm` | Integer | 0 - 3000 | Total rainfall in millimeters |
| `humidity_percent` | Float | 30 - 100 | Average humidity percentage |
| `sunshine_hours` | Float | 2 - 12 | Daily sunshine hours |
| `soil_ph` | Float | 4 - 9 | Soil pH level |
| `soil_nitrogen` | Integer | 50 - 500 | Soil nitrogen content (kg/ha) |
| `soil_phosphorus` | Integer | 5 - 80 | Soil phosphorus content (kg/ha) |
| `soil_potassium` | Integer | 50 - 400 | Soil potassium content (kg/ha) |
| `organic_matter_percent` | Float | 0.5 - 6 | Soil organic matter percentage |
| `irrigation_frequency` | Integer | 0 - 30 | Number of irrigation events per season |
| `fertilizer_used` | Integer | 0 or 1 | Whether fertilizer was used (1=Yes, 0=No) |
| `pesticide_used` | Integer | 0 or 1 | Whether pesticide was used (1=Yes, 0=No) |
| `seeds_quality` | String | Low/Medium/High | Quality of seeds used |

#### Response
```json
{
  "status": "success",
  "prediction": {
    "predicted_yield": 4567.89,
    "confidence": 0.87,
    "prediction_std": 245.12,
    "unit": "kg/hectare"
  },
  "input_data": { ... }
}
```

#### Error Response
```json
{
  "error": "Missing required fields",
  "missing_fields": ["crop", "district"]
}
```

---

### 4. Recommendations
**POST** `/recommendations`

Get yield prediction along with farming recommendations.

#### Request Body
Same as `/predict` endpoint.

#### Response
```json
{
  "status": "success",
  "prediction": {
    "predicted_yield": 4567.89,
    "confidence": 0.87,
    "prediction_std": 245.12,
    "unit": "kg/hectare"
  },
  "recommendations": {
    "general": [
      "Consider using high-yielding rice varieties",
      "Ensure proper water management during flowering stage"
    ],
    "irrigation": [
      "Current irrigation frequency is adequate",
      "Monitor soil moisture levels regularly"
    ],
    "fertilization": [
      "Apply nitrogen-rich fertilizers to improve soil nitrogen",
      "Consider adding phosphorus fertilizers for better root development"
    ],
    "pest_management": [
      "Implement integrated pest management practices",
      "Regular monitoring for pest and disease symptoms"
    ]
  },
  "input_data": { ... }
}
```

---

### 5. Model Information
**GET** `/model-info`

Get information about the loaded ML model.

#### Response
```json
{
  "status": "success",
  "model_info": {
    "model_type": "random_forest",
    "is_trained": true,
    "metrics": {
      "mae": 234.56,
      "mse": 123456.78,
      "rmse": 351.36,
      "r2": 0.8567,
      "cv_r2_mean": 0.8423,
      "cv_r2_std": 0.0234
    },
    "feature_columns": ["area_hectares", "avg_temperature", ...],
    "target_column": "yield"
  },
  "feature_importance": [
    ["rainfall_mm", 0.1234],
    ["soil_nitrogen", 0.1098],
    ["avg_temperature", 0.0987],
    ["irrigation_frequency", 0.0876],
    ["soil_phosphorus", 0.0765]
  ]
}
```

---

### 6. Supported Crops
**GET** `/supported-crops`

Get list of crops supported by the model.

#### Response
```json
{
  "status": "success",
  "crops": ["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Groundnut"]
}
```

---

### 7. Supported Districts
**GET** `/supported-districts`

Get list of Odisha districts supported by the model.

#### Response
```json
{
  "status": "success", 
  "districts": [
    "Cuttack", "Khorda", "Puri", "Ganjam", "Mayurbhanj",
    "Balasore", "Sambalpur", "Angul", "Dhenkanal", "Koraput"
  ]
}
```

---

### 8. Sample Data
**GET** `/sample-data`

Get sample input data for testing.

#### Response
```json
{
  "status": "success",
  "sample_data": {
    "crop": "Rice",
    "district": "Cuttack",
    "area_hectares": 2.5,
    "avg_temperature": 28,
    "rainfall_mm": 1200,
    "humidity_percent": 75,
    "sunshine_hours": 6,
    "soil_ph": 6.5,
    "soil_nitrogen": 300,
    "soil_phosphorus": 35,
    "soil_potassium": 200,
    "organic_matter_percent": 2.5,
    "irrigation_frequency": 8,
    "fertilizer_used": 1,
    "pesticide_used": 1,
    "seeds_quality": "High"
  }
}
```

---

### 9. Retrain Model
**POST** `/retrain-model`

Retrain the model with new data size (for demonstration).

#### Request Body
```json
{
  "data_size": 3000
}
```

#### Response
```json
{
  "status": "success",
  "message": "Model retrained successfully",
  "data_size": 3000,
  "model_metrics": {
    "r2": 0.8567,
    "rmse": 351.36,
    "mae": 234.56
  }
}
```

---

## Error Codes

### HTTP Status Codes
- `200 OK`: Successful request
- `400 Bad Request`: Invalid input data
- `404 Not Found`: Endpoint not found
- `500 Internal Server Error`: Server/model error

### Error Response Format
```json
{
  "error": "Error type",
  "message": "Detailed error description",
  "status": "error"
}
```

### Common Errors

#### Missing Required Fields
```json
{
  "error": "Missing required fields",
  "missing_fields": ["crop", "district", "area_hectares"]
}
```

#### Invalid Input Values
```json
{
  "error": "Invalid input values",
  "message": "soil_ph must be between 4 and 9"
}
```

#### Model Not Ready
```json
{
  "error": "Model not initialized",
  "message": "Machine learning model is not ready for predictions"
}
```

---

## Usage Examples

### Python Request Example
```python
import requests
import json

# API base URL
base_url = "http://localhost:5000"

# Sample farm data
farm_data = {
    "crop": "Rice",
    "district": "Cuttack",
    "area_hectares": 2.5,
    "avg_temperature": 28,
    "rainfall_mm": 1200,
    "humidity_percent": 75,
    "sunshine_hours": 6,
    "soil_ph": 6.5,
    "soil_nitrogen": 300,
    "soil_phosphorus": 35,
    "soil_potassium": 200,
    "organic_matter_percent": 2.5,
    "irrigation_frequency": 8,
    "fertilizer_used": 1,
    "pesticide_used": 1,
    "seeds_quality": "High"
}

# Make prediction request
response = requests.post(
    f"{base_url}/recommendations",
    json=farm_data,
    headers={"Content-Type": "application/json"}
)

if response.status_code == 200:
    result = response.json()
    prediction = result["prediction"]
    recommendations = result["recommendations"]
    
    print(f"Predicted Yield: {prediction['predicted_yield']:.2f} kg/hectare")
    print(f"Confidence: {prediction['confidence']:.2f}")
    
    for category, recs in recommendations.items():
        if recs:
            print(f"\n{category.title()} Recommendations:")
            for rec in recs:
                print(f"  - {rec}")
else:
    print(f"Error: {response.status_code}")
    print(response.text)
```

### cURL Example
```bash
# Get model health
curl -X GET http://localhost:5000/health

# Make prediction
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "crop": "Rice",
    "district": "Cuttack", 
    "area_hectares": 2.5,
    "avg_temperature": 28,
    "rainfall_mm": 1200,
    "humidity_percent": 75,
    "sunshine_hours": 6,
    "soil_ph": 6.5,
    "soil_nitrogen": 300,
    "soil_phosphorus": 35,
    "soil_potassium": 200,
    "organic_matter_percent": 2.5,
    "irrigation_frequency": 8,
    "fertilizer_used": 1,
    "pesticide_used": 1,
    "seeds_quality": "High"
  }'
```

### JavaScript Fetch Example
```javascript
// Sample farm data
const farmData = {
  crop: "Rice",
  district: "Cuttack",
  area_hectares: 2.5,
  avg_temperature: 28,
  rainfall_mm: 1200,
  humidity_percent: 75,
  sunshine_hours: 6,
  soil_ph: 6.5,
  soil_nitrogen: 300,
  soil_phosphorus: 35,
  soil_potassium: 200,
  organic_matter_percent: 2.5,
  irrigation_frequency: 8,
  fertilizer_used: 1,
  pesticide_used: 1,
  seeds_quality: "High"
};

// Make API request
fetch('http://localhost:5000/recommendations', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify(farmData)
})
.then(response => response.json())
.then(data => {
  console.log('Prediction:', data.prediction);
  console.log('Recommendations:', data.recommendations);
})
.catch(error => {
  console.error('Error:', error);
});
```

---

## Rate Limiting and Performance

### Current Limitations
- No rate limiting implemented in MVP
- Synchronous request processing
- Single model instance

### Performance Considerations
- Model prediction time: ~50-100ms
- Training time: 2-5 seconds (depending on data size)
- Memory usage: ~100MB for loaded model
- Concurrent requests: Limited by Flask development server

### Production Recommendations
- Implement request rate limiting
- Use production WSGI server (Gunicorn)
- Add model caching for frequently used predictions
- Implement request queuing for model retraining

---

## Security Considerations

### Current Security
- No authentication required (MVP only)
- Input validation for all endpoints
- CORS enabled for web interface

### Production Security Recommendations
- Implement API key authentication
- Add request rate limiting
- Input sanitization and validation
- HTTPS encryption
- Request logging and monitoring

---

## Changelog

### Version 1.0.0 (Initial Release)
- Basic prediction and recommendation endpoints
- Support for 6 crops and 10 districts
- Random Forest model with 85%+ accuracy
- Web interface integration
- Comprehensive error handling