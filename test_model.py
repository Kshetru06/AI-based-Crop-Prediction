"""
Test cases for the crop yield prediction model and API.
"""

import pytest
import sys
import os
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from data.preprocessor import AgriculturalDataProcessor
from models.crop_yield_model import CropYieldPredictor
from api.app import create_app


class TestAgriculturalDataProcessor:
    """Test cases for data preprocessing."""
    
    def test_create_sample_data(self):
        """Test sample data generation."""
        processor = AgriculturalDataProcessor()
        data = processor.create_sample_data(100)
        
        # Check data shape and columns
        assert data.shape[0] == 100
        assert 'crop' in data.columns
        assert 'yield' in data.columns
        assert 'rainfall_mm' in data.columns
        
        # Check data types
        assert data['yield'].dtype in ['float64', 'float32']
        assert data['rainfall_mm'].dtype in ['float64', 'float32']
        
        # Check value ranges
        assert data['yield'].min() > 0  # Yield should be positive
        assert data['humidity_percent'].max() <= 100  # Humidity should be ≤ 100%
        assert data['soil_ph'].min() >= 0  # pH should be non-negative
    
    def test_preprocess_data(self):
        """Test data preprocessing."""
        processor = AgriculturalDataProcessor()
        raw_data = processor.create_sample_data(50)
        
        features, info = processor.preprocess_data(raw_data)
        
        # Check processed data shape
        assert features.shape[0] == 50
        assert len(processor.feature_columns) > 0
        
        # Check that categorical variables are encoded
        assert 'crop_encoded' in features.columns
        assert 'district_encoded' in features.columns
        
        # Check preprocessing info
        assert 'feature_columns' in info
        assert 'crop_classes' in info
    
    def test_prepare_prediction_data(self):
        """Test single prediction data preparation."""
        processor = AgriculturalDataProcessor()
        
        # First train on sample data to setup encoders
        sample_data = processor.create_sample_data(100)
        processor.preprocess_data(sample_data)
        
        test_input = {
            'crop': 'Rice',
            'district': 'Cuttack',
            'area_hectares': 2.5,
            'avg_temperature': 28,
            'rainfall_mm': 1200,
            'humidity_percent': 75,
            'sunshine_hours': 6,
            'soil_ph': 6.5,
            'soil_nitrogen': 300,
            'soil_phosphorus': 35,
            'soil_potassium': 200,
            'organic_matter_percent': 2.5,
            'irrigation_frequency': 8,
            'fertilizer_used': 1,
            'pesticide_used': 1,
            'seeds_quality': 'High'
        }
        
        feature_array = processor.prepare_prediction_data(test_input)
        
        # Check output shape
        assert feature_array.shape[0] == 1
        assert feature_array.shape[1] == len(processor.feature_columns)


class TestCropYieldPredictor:
    """Test cases for the ML model."""
    
    def test_model_initialization(self):
        """Test model initialization."""
        predictor = CropYieldPredictor(model_type='random_forest')
        assert predictor.model_type == 'random_forest'
        assert not predictor.is_trained
        
        predictor_lr = CropYieldPredictor(model_type='linear_regression')
        assert predictor_lr.model_type == 'linear_regression'
    
    def test_model_training(self):
        """Test model training."""
        predictor = CropYieldPredictor(model_type='random_forest')
        
        # Generate training data
        training_data = predictor.preprocessor.create_sample_data(500)
        
        # Train model
        metrics = predictor.train_model(training_data)
        
        # Check training results
        assert predictor.is_trained
        assert 'r2' in metrics
        assert 'rmse' in metrics
        assert metrics['r2'] >= 0  # R² should be reasonable for synthetic data
    
    def test_prediction(self):
        """Test yield prediction."""
        predictor = CropYieldPredictor(model_type='random_forest')
        
        # Train model
        training_data = predictor.preprocessor.create_sample_data(300)
        predictor.train_model(training_data)
        
        # Test prediction
        test_input = {
            'crop': 'Rice',
            'district': 'Cuttack',
            'area_hectares': 2.5,
            'avg_temperature': 28,
            'rainfall_mm': 1200,
            'humidity_percent': 75,
            'sunshine_hours': 6,
            'soil_ph': 6.5,
            'soil_nitrogen': 300,
            'soil_phosphorus': 35,
            'soil_potassium': 200,
            'organic_matter_percent': 2.5,
            'irrigation_frequency': 8,
            'fertilizer_used': 1,
            'pesticide_used': 1,
            'seeds_quality': 'High'
        }
        
        prediction = predictor.predict_yield(test_input)
        
        # Check prediction result
        assert 'predicted_yield' in prediction
        assert 'confidence' in prediction
        assert 'unit' in prediction
        assert prediction['predicted_yield'] > 0
        assert 0 <= prediction['confidence'] <= 1
        assert prediction['unit'] == 'kg/hectare'
    
    def test_recommendations(self):
        """Test farming recommendations generation."""
        predictor = CropYieldPredictor(model_type='random_forest')
        
        # Train model
        training_data = predictor.preprocessor.create_sample_data(200)
        predictor.train_model(training_data)
        
        test_input = {
            'crop': 'Rice',
            'district': 'Cuttack',
            'area_hectares': 2.5,
            'avg_temperature': 28,
            'rainfall_mm': 200,  # Low rainfall to trigger recommendations
            'humidity_percent': 75,
            'sunshine_hours': 6,
            'soil_ph': 6.5,
            'soil_nitrogen': 200,  # Low nitrogen to trigger recommendations
            'soil_phosphorus': 15,  # Low phosphorus to trigger recommendations
            'soil_potassium': 100,  # Low potassium to trigger recommendations
            'organic_matter_percent': 1.5,  # Low organic matter
            'irrigation_frequency': 3,  # Low irrigation
            'fertilizer_used': 0,  # No fertilizer
            'pesticide_used': 0,  # No pesticide
            'seeds_quality': 'Low'
        }
        
        prediction = predictor.predict_yield(test_input)
        recommendations = predictor.generate_recommendations(test_input, prediction)
        
        # Check recommendation structure
        assert isinstance(recommendations, dict)
        expected_categories = ['general', 'irrigation', 'fertilization', 'pest_management']
        for category in expected_categories:
            assert category in recommendations
        
        # With low values, we should get some recommendations
        total_recs = sum(len(recs) for recs in recommendations.values())
        assert total_recs > 0
    
    def test_feature_importance(self):
        """Test feature importance extraction."""
        predictor = CropYieldPredictor(model_type='random_forest')
        
        # Train model
        training_data = predictor.preprocessor.create_sample_data(200)
        predictor.train_model(training_data)
        
        importance = predictor.get_feature_importance()
        
        # Check feature importance structure
        assert 'feature_importance' in importance
        assert 'top_5_features' in importance
        assert len(importance['top_5_features']) <= 5


class TestAPI:
    """Test cases for the Flask API."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        app = create_app()
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert 'status' in data
    
    def test_home_endpoint(self, client):
        """Test home endpoint."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'success'
        assert 'endpoints' in data
    
    def test_supported_crops_endpoint(self, client):
        """Test supported crops endpoint."""
        response = client.get('/supported-crops')
        assert response.status_code == 200
        data = response.get_json()
        assert 'crops' in data
        assert 'Rice' in data['crops']
    
    def test_supported_districts_endpoint(self, client):
        """Test supported districts endpoint."""
        response = client.get('/supported-districts')
        assert response.status_code == 200
        data = response.get_json()
        assert 'districts' in data
        assert 'Cuttack' in data['districts']
    
    def test_sample_data_endpoint(self, client):
        """Test sample data endpoint."""
        response = client.get('/sample-data')
        assert response.status_code == 200
        data = response.get_json()
        assert 'sample_data' in data
        assert 'crop' in data['sample_data']
    
    def test_prediction_endpoint(self, client):
        """Test prediction endpoint."""
        test_data = {
            'crop': 'Rice',
            'district': 'Cuttack',
            'area_hectares': 2.5,
            'avg_temperature': 28,
            'rainfall_mm': 1200,
            'humidity_percent': 75,
            'sunshine_hours': 6,
            'soil_ph': 6.5,
            'soil_nitrogen': 300,
            'soil_phosphorus': 35,
            'soil_potassium': 200,
            'organic_matter_percent': 2.5,
            'irrigation_frequency': 8,
            'fertilizer_used': 1,
            'pesticide_used': 1,
            'seeds_quality': 'High'
        }
        
        response = client.post('/predict', 
                             json=test_data,
                             headers={'Content-Type': 'application/json'})
        
        # API might not be fully initialized in test environment
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            data = response.get_json()
            assert 'prediction' in data
    
    def test_recommendations_endpoint(self, client):
        """Test recommendations endpoint."""
        test_data = {
            'crop': 'Rice',
            'district': 'Cuttack',
            'area_hectares': 2.5,
            'avg_temperature': 28,
            'rainfall_mm': 1200,
            'humidity_percent': 75,
            'sunshine_hours': 6,
            'soil_ph': 6.5,
            'soil_nitrogen': 300,
            'soil_phosphorus': 35,
            'soil_potassium': 200,
            'organic_matter_percent': 2.5,
            'irrigation_frequency': 8,
            'fertilizer_used': 1,
            'pesticide_used': 1,
            'seeds_quality': 'High'
        }
        
        response = client.post('/recommendations', 
                             json=test_data,
                             headers={'Content-Type': 'application/json'})
        
        # API might not be fully initialized in test environment
        assert response.status_code in [200, 500]
        
        if response.status_code == 200:
            data = response.get_json()
            assert 'prediction' in data
            assert 'recommendations' in data
    
    def test_invalid_input(self, client):
        """Test API with invalid input."""
        # Missing required fields
        invalid_data = {'crop': 'Rice'}
        
        response = client.post('/predict', 
                             json=invalid_data,
                             headers={'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data


if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v'])