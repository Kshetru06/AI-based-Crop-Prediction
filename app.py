"""
Flask API for AI-Powered Crop Yield Prediction System

This module provides RESTful API endpoints for crop yield prediction
and farming recommendations.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import logging
from typing import Dict, Any
import traceback

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from models.crop_yield_model import CropYieldPredictor, train_and_save_model
from data.preprocessor import AgriculturalDataProcessor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Global model instance
predictor = None
model_path = None


def initialize_model():
    """Initialize or load the ML model."""
    global predictor, model_path
    
    model_dir = os.path.join(os.path.dirname(__file__), '..', 'models')
    model_path = os.path.join(model_dir, 'crop_yield_random_forest_model.joblib')
    
    try:
        # Try to load existing model
        predictor = CropYieldPredictor()
        predictor.load_model(model_path)
        logger.info("Model loaded successfully")
    except FileNotFoundError:
        logger.info("No existing model found. Training new model...")
        # Train new model if none exists
        model_path = train_and_save_model(data_size=2000, model_type='random_forest')
        predictor = CropYieldPredictor()
        predictor.load_model(model_path)
        logger.info("New model trained and loaded successfully")
    except Exception as e:
        logger.error(f"Error initializing model: {e}")
        raise


@app.route('/', methods=['GET'])
def home():
    """Health check endpoint."""
    return jsonify({
        'status': 'success',
        'message': 'AI-Powered Crop Yield Prediction API is running',
        'version': '1.0.0',
        'endpoints': [
            '/predict',
            '/recommendations',
            '/model-info',
            '/supported-crops',
            '/supported-districts',
            '/health'
        ]
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Detailed health check."""
    try:
        model_info = predictor.get_model_info() if predictor else None
        return jsonify({
            'status': 'healthy',
            'model_loaded': predictor is not None,
            'model_trained': model_info['is_trained'] if model_info else False,
            'model_type': model_info['model_type'] if model_info else None
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500


@app.route('/predict', methods=['POST'])
def predict_yield():
    """
    Predict crop yield based on input parameters.
    
    Expected JSON payload:
    {
        \"crop\": \"Rice\",
        \"district\": \"Cuttack\",
        \"area_hectares\": 2.5,
        \"avg_temperature\": 28,
        \"rainfall_mm\": 1200,
        \"humidity_percent\": 75,
        \"sunshine_hours\": 6,
        \"soil_ph\": 6.5,
        \"soil_nitrogen\": 300,
        \"soil_phosphorus\": 35,
        \"soil_potassium\": 200,
        \"organic_matter_percent\": 2.5,
        \"irrigation_frequency\": 8,
        \"fertilizer_used\": 1,
        \"pesticide_used\": 1,
        \"seeds_quality\": \"High\"
    }
    """
    try:
        if not predictor:
            return jsonify({'error': 'Model not initialized'}), 500
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No input data provided'}), 400
        
        # Validate required fields
        required_fields = [
            'crop', 'district', 'area_hectares', 'avg_temperature', 'rainfall_mm',
            'humidity_percent', 'sunshine_hours', 'soil_ph', 'soil_nitrogen',
            'soil_phosphorus', 'soil_potassium', 'organic_matter_percent',
            'irrigation_frequency', 'fertilizer_used', 'pesticide_used', 'seeds_quality'
        ]
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': 'Missing required fields',
                'missing_fields': missing_fields
            }), 400
        
        # Make prediction
        prediction = predictor.predict_yield(data)
        
        return jsonify({
            'status': 'success',
            'prediction': prediction,
            'input_data': data
        })
        
    except Exception as e:
        logger.error(f"Error in prediction: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500


@app.route('/recommendations', methods=['POST'])
def get_recommendations():
    """
    Get farming recommendations based on input parameters and prediction.
    
    Expected JSON payload: Same as /predict endpoint
    """
    try:
        if not predictor:
            return jsonify({'error': 'Model not initialized'}), 500
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No input data provided'}), 400
        
        # Make prediction first
        prediction = predictor.predict_yield(data)
        
        # Generate recommendations
        recommendations = predictor.generate_recommendations(data, prediction)
        
        return jsonify({
            'status': 'success',
            'prediction': prediction,
            'recommendations': recommendations,
            'input_data': data
        })
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        return jsonify({
            'error': 'Recommendation generation failed',
            'message': str(e)
        }), 500


@app.route('/model-info', methods=['GET'])
def get_model_info():
    """Get information about the loaded model."""
    try:
        if not predictor:
            return jsonify({'error': 'Model not initialized'}), 500
        
        model_info = predictor.get_model_info()
        feature_importance = predictor.get_feature_importance()
        
        return jsonify({
            'status': 'success',
            'model_info': model_info,
            'feature_importance': feature_importance.get('top_5_features', [])
        })
        
    except Exception as e:
        return jsonify({
            'error': 'Failed to get model info',
            'message': str(e)
        }), 500


@app.route('/supported-crops', methods=['GET'])
def get_supported_crops():
    """Get list of supported crops."""
    crops = ['Rice', 'Wheat', 'Maize', 'Sugarcane', 'Cotton', 'Groundnut']
    return jsonify({
        'status': 'success',
        'crops': crops
    })


@app.route('/supported-districts', methods=['GET'])
def get_supported_districts():
    """Get list of supported districts in Odisha."""
    districts = [
        'Cuttack', 'Khorda', 'Puri', 'Ganjam', 'Mayurbhanj',
        'Balasore', 'Sambalpur', 'Angul', 'Dhenkanal', 'Koraput'
    ]
    return jsonify({
        'status': 'success',
        'districts': districts
    })


@app.route('/sample-data', methods=['GET'])
def get_sample_data():
    """Get sample input data for testing."""
    sample = {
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
    
    return jsonify({
        'status': 'success',
        'sample_data': sample
    })


@app.route('/retrain-model', methods=['POST'])
def retrain_model():
    """
    Retrain the model with new data size (for demonstration purposes).
    
    Expected JSON payload:
    {
        \"data_size\": 3000
    }
    """
    try:
        global predictor, model_path
        
        data = request.get_json()
        data_size = data.get('data_size', 2000) if data else 2000
        
        # Validate data size
        if data_size < 100 or data_size > 10000:
            return jsonify({
                'error': 'Invalid data size. Must be between 100 and 10000'
            }), 400
        
        logger.info(f"Retraining model with {data_size} samples...")
        
        # Train new model
        new_model_path = train_and_save_model(data_size=data_size, model_type='random_forest')
        
        # Load the new model
        predictor = CropYieldPredictor()
        predictor.load_model(new_model_path)
        model_path = new_model_path
        
        model_info = predictor.get_model_info()
        
        return jsonify({
            'status': 'success',
            'message': 'Model retrained successfully',
            'data_size': data_size,
            'model_metrics': model_info['metrics']
        })
        
    except Exception as e:
        logger.error(f"Error retraining model: {e}")
        return jsonify({
            'error': 'Model retraining failed',
            'message': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Endpoint not found',
        'message': 'The requested endpoint does not exist'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500


def create_app():
    """Application factory pattern."""
    initialize_model()
    return app


if __name__ == '__main__':
    try:
        initialize_model()
        logger.info("Starting Flask API server...")
        port = int(os.environ.get('PORT', 5001))
        app.run(
            host='0.0.0.0',
            port=port,
            debug=os.environ.get('FLASK_ENV') != 'production'
        )
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)