"""
Crop Yield Prediction ML Model

This module implements machine learning models for predicting crop yields
and providing farming recommendations based on agricultural data.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
from typing import Dict, List, Tuple, Optional
import logging
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from data.preprocessor import AgriculturalDataProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CropYieldPredictor:
    """
    Main class for crop yield prediction using machine learning.
    """
    
    def __init__(self, model_type: str = 'random_forest'):
        self.model_type = model_type
        self.model = None
        self.preprocessor = AgriculturalDataProcessor()
        self.is_trained = False
        self.model_metrics = {}
        
        # Initialize model based on type
        if model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42
            )
        elif model_type == 'linear_regression':
            self.model = LinearRegression()
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
    
    def train_model(self, train_data: pd.DataFrame, validation_split: float = 0.2) -> Dict:
        """
        Train the crop yield prediction model.
        
        Args:
            train_data: DataFrame with training data
            validation_split: Fraction of data to use for validation
            
        Returns:
            Dictionary with training metrics
        """
        logger.info(f"Training {self.model_type} model...")
        
        # Preprocess the data
        features, preprocessing_info = self.preprocessor.preprocess_data(train_data)
        target = train_data[self.preprocessor.target_column]
        
        # Split data for training and validation
        X_train, X_val, y_train, y_val = train_test_split(
            features, target, test_size=validation_split, random_state=42
        )
        
        # Train the model
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        # Make predictions on validation set
        y_pred = self.model.predict(X_val)
        
        # Calculate metrics
        metrics = {
            'mae': mean_absolute_error(y_val, y_pred),
            'mse': mean_squared_error(y_val, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_val, y_pred)),
            'r2': r2_score(y_val, y_pred)
        }
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, features, target, cv=5, scoring='r2')
        metrics['cv_r2_mean'] = cv_scores.mean()
        metrics['cv_r2_std'] = cv_scores.std()
        
        self.model_metrics = metrics
        
        logger.info(f"Model trained successfully!")
        logger.info(f"Validation R² Score: {metrics['r2']:.4f}")
        logger.info(f"Validation RMSE: {metrics['rmse']:.2f}")
        logger.info(f"Cross-validation R² Score: {metrics['cv_r2_mean']:.4f} ± {metrics['cv_r2_std']:.4f}")
        
        return metrics
    
    def predict_yield(self, input_data: Dict) -> Dict:
        """
        Predict crop yield for given input parameters.
        
        Args:
            input_data: Dictionary with input features
            
        Returns:
            Dictionary with prediction and confidence information
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Prepare prediction data
        feature_array = self.preprocessor.prepare_prediction_data(input_data)
        
        # Make prediction
        predicted_yield = self.model.predict(feature_array)[0]
        
        # Calculate prediction confidence (for Random Forest)
        confidence = 0.8  # Default confidence
        prediction_std = 0.0
        
        if self.model_type == 'random_forest':
            # Get predictions from all trees for confidence estimation
            tree_predictions = np.array([tree.predict(feature_array)[0] 
                                       for tree in self.model.estimators_])
            prediction_std = np.std(tree_predictions)
            
            # Simple confidence metric based on standard deviation
            confidence = max(0.1, 1 - (prediction_std / predicted_yield))
        
        result = {
            'predicted_yield': max(0, predicted_yield),  # Ensure non-negative
            'confidence': confidence,
            'prediction_std': prediction_std,
            'unit': 'kg/hectare'
        }
        
        return result
    
    def get_feature_importance(self) -> Dict:
        """
        Get feature importance for interpretation.
        
        Returns:
            Dictionary with feature importance information
        """
        if not self.is_trained:
            raise ValueError("Model must be trained to get feature importance")
        
        if hasattr(self.model, 'feature_importances_'):
            feature_names = self.preprocessor.feature_columns
            importances = self.model.feature_importances_
            
            # Create sorted list of features by importance
            feature_importance = sorted(
                zip(feature_names, importances),
                key=lambda x: x[1],
                reverse=True
            )
            
            return {
                'feature_importance': feature_importance,
                'top_5_features': feature_importance[:5]
            }
        else:
            return {'message': 'Feature importance not available for this model type'}
    
    def generate_recommendations(self, input_data: Dict, prediction_result: Dict) -> Dict:
        """
        Generate farming recommendations based on input data and prediction.
        
        Args:
            input_data: Original input parameters
            prediction_result: Prediction result from predict_yield
            
        Returns:
            Dictionary with recommendations
        """
        recommendations = {
            'general': [],
            'irrigation': [],
            'fertilization': [],
            'pest_management': []
        }
        
        predicted_yield = prediction_result['predicted_yield']
        
        # General recommendations based on crop type
        crop = input_data.get('crop', 'Unknown')
        if crop == 'Rice':
            if predicted_yield < 3500:
                recommendations['general'].append("Consider using high-yielding rice varieties")
                recommendations['general'].append("Ensure proper water management during flowering stage")
        elif crop == 'Wheat':
            if predicted_yield < 2500:
                recommendations['general'].append("Consider timely sowing for better wheat yields")
                recommendations['general'].append("Ensure adequate drainage to prevent waterlogging")
        
        # Irrigation recommendations
        rainfall = input_data.get('rainfall_mm', 0)
        irrigation_freq = input_data.get('irrigation_frequency', 0)
        
        if rainfall < 300:
            recommendations['irrigation'].append("Increase irrigation frequency due to low rainfall")
        elif rainfall > 800:
            recommendations['irrigation'].append("Reduce irrigation and ensure proper drainage")
        
        if irrigation_freq < 5:
            recommendations['irrigation'].append("Consider increasing irrigation frequency for better yields")
        
        # Fertilization recommendations
        soil_nitrogen = input_data.get('soil_nitrogen', 0)
        soil_phosphorus = input_data.get('soil_phosphorus', 0)
        soil_potassium = input_data.get('soil_potassium', 0)
        fertilizer_used = input_data.get('fertilizer_used', 0)
        
        if soil_nitrogen < 250:
            recommendations['fertilization'].append("Apply nitrogen-rich fertilizers to improve soil nitrogen")
        if soil_phosphorus < 25:
            recommendations['fertilization'].append("Add phosphorus fertilizers for better root development")
        if soil_potassium < 150:
            recommendations['fertilization'].append("Apply potash to increase soil potassium content")
        
        if not fertilizer_used:
            recommendations['fertilization'].append("Consider using balanced NPK fertilizers for better yields")
        
        # Pest management
        pesticide_used = input_data.get('pesticide_used', 0)
        humidity = input_data.get('humidity_percent', 0)
        
        if humidity > 80 and not pesticide_used:
            recommendations['pest_management'].append("High humidity may increase pest risk - consider preventive measures")
        
        if not pesticide_used:
            recommendations['pest_management'].append("Implement integrated pest management practices")
        
        # Soil health recommendations
        soil_ph = input_data.get('soil_ph', 7)
        organic_matter = input_data.get('organic_matter_percent', 0)
        
        if soil_ph < 6.0:
            recommendations['general'].append("Consider liming to increase soil pH for better nutrient uptake")
        elif soil_ph > 8.0:
            recommendations['general'].append("Consider adding organic matter to reduce soil alkalinity")
        
        if organic_matter < 2.0:
            recommendations['general'].append("Add compost or organic manure to improve soil organic matter")
        
        # Seed quality recommendations
        seed_quality = input_data.get('seeds_quality', 'Medium')
        if seed_quality == 'Low':
            recommendations['general'].append("Invest in high-quality certified seeds for better yields")
        
        return recommendations
    
    def save_model(self, filepath: str) -> None:
        """
        Save the trained model and preprocessor.
        
        Args:
            filepath: Path to save the model
        """
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'preprocessor': self.preprocessor,
            'model_type': self.model_type,
            'metrics': self.model_metrics,
            'is_trained': self.is_trained
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """
        Load a trained model and preprocessor.
        
        Args:
            filepath: Path to the saved model
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.preprocessor = model_data['preprocessor']
        self.model_type = model_data['model_type']
        self.model_metrics = model_data['metrics']
        self.is_trained = model_data['is_trained']
        
        logger.info(f"Model loaded from {filepath}")
    
    def get_model_info(self) -> Dict:
        """
        Get information about the trained model.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_type': self.model_type,
            'is_trained': self.is_trained,
            'metrics': self.model_metrics,
            'feature_columns': self.preprocessor.feature_columns,
            'target_column': self.preprocessor.target_column
        }


def train_and_save_model(data_size: int = 5000, model_type: str = 'random_forest') -> str:
    """
    Train a new model with sample data and save it.
    
    Args:
        data_size: Number of samples to generate for training
        model_type: Type of model to train
        
    Returns:
        Path to the saved model
    """
    # Create model
    predictor = CropYieldPredictor(model_type=model_type)
    
    # Generate training data
    training_data = predictor.preprocessor.create_sample_data(data_size)
    
    # Train model
    metrics = predictor.train_model(training_data)
    
    # Save model
    model_dir = os.path.join(os.path.dirname(__file__))
    model_path = os.path.join(model_dir, f'crop_yield_{model_type}_model.joblib')
    predictor.save_model(model_path)
    
    return model_path


if __name__ == "__main__":
    # Test the model
    logger.info("Testing Crop Yield Prediction Model")
    
    # Train and test model
    model_path = train_and_save_model(data_size=1000, model_type='random_forest')
    
    # Test prediction
    predictor = CropYieldPredictor()
    predictor.load_model(model_path)
    
    # Sample prediction input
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
    
    # Make prediction
    prediction = predictor.predict_yield(test_input)
    recommendations = predictor.generate_recommendations(test_input, prediction)
    
    print(f"\nTest Prediction:")
    print(f"Predicted Yield: {prediction['predicted_yield']:.2f} {prediction['unit']}")
    print(f"Confidence: {prediction['confidence']:.2f}")
    
    print(f"\nRecommendations:")
    for category, recs in recommendations.items():
        if recs:
            print(f"\n{category.title()}:")
            for rec in recs:
                print(f"  - {rec}")
    
    # Feature importance
    importance = predictor.get_feature_importance()
    print(f"\nTop 5 Important Features:")
    for feature, score in importance['top_5_features']:
        print(f"  {feature}: {score:.4f}")