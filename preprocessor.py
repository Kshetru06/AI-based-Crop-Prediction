"""
Agricultural Data Preprocessing Module

This module handles data preprocessing for crop yield prediction,
including weather data, soil metrics, and crop information normalization.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Dict, List, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgriculturalDataProcessor:
    """
    Main class for processing agricultural data for crop yield prediction.
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.target_column = 'yield'
        
    def create_sample_data(self, n_samples: int = 1000) -> pd.DataFrame:
        """
        Create sample agricultural data for testing and demonstration.
        
        Args:
            n_samples: Number of sample records to generate
            
        Returns:
            DataFrame with sample agricultural data
        """
        np.random.seed(42)
        
        # Sample crops common in Odisha
        crops = ['Rice', 'Wheat', 'Maize', 'Sugarcane', 'Cotton', 'Groundnut']
        
        # Sample districts in Odisha
        districts = ['Cuttack', 'Khorda', 'Puri', 'Ganjam', 'Mayurbhanj', 
                    'Balasore', 'Sambalpur', 'Angul', 'Dhenkanal', 'Koraput']
        
        data = {
            'crop': np.random.choice(crops, n_samples),
            'district': np.random.choice(districts, n_samples),
            'year': np.random.randint(2018, 2024, n_samples),
            'area_hectares': np.random.uniform(0.5, 50.0, n_samples),
            
            # Weather features
            'avg_temperature': np.random.normal(27, 5, n_samples),  # Celsius
            'rainfall_mm': np.random.gamma(2, 200, n_samples),  # mm per season
            'humidity_percent': np.random.uniform(60, 90, n_samples),
            'sunshine_hours': np.random.uniform(4, 10, n_samples),
            
            # Soil features
            'soil_ph': np.random.normal(6.5, 0.8, n_samples),
            'soil_nitrogen': np.random.uniform(200, 400, n_samples),  # kg/ha
            'soil_phosphorus': np.random.uniform(15, 60, n_samples),  # kg/ha
            'soil_potassium': np.random.uniform(100, 300, n_samples),  # kg/ha
            'organic_matter_percent': np.random.uniform(1.0, 4.0, n_samples),
            
            # Farming practices
            'irrigation_frequency': np.random.randint(0, 20, n_samples),  # times per season
            'fertilizer_used': np.random.choice([0, 1], n_samples, p=[0.2, 0.8]),  # binary
            'pesticide_used': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),  # binary
            'seeds_quality': np.random.choice(['Low', 'Medium', 'High'], n_samples),
        }
        
        # Create synthetic yield based on features (for realistic data)
        df = pd.DataFrame(data)
        
        # Create yield based on realistic relationships
        base_yield = np.where(df['crop'] == 'Rice', 4000,
                     np.where(df['crop'] == 'Wheat', 3000,
                     np.where(df['crop'] == 'Maize', 5000,
                     np.where(df['crop'] == 'Sugarcane', 70000,
                     np.where(df['crop'] == 'Cotton', 800, 2000)))))  # kg/ha
        
        # Add effects of various factors
        weather_effect = (
            0.1 * (df['rainfall_mm'] / 500) +
            0.05 * (df['avg_temperature'] / 30) +
            0.03 * (df['humidity_percent'] / 80)
        )
        
        soil_effect = (
            0.1 * (df['soil_nitrogen'] / 300) +
            0.05 * (df['soil_phosphorus'] / 40) +
            0.05 * (df['soil_potassium'] / 200)
        )
        
        management_effect = (
            0.1 * df['fertilizer_used'] +
            0.05 * df['pesticide_used'] +
            0.1 * (df['irrigation_frequency'] / 15)
        )
        
        # Quality effect
        quality_effect = np.where(df['seeds_quality'] == 'High', 0.15,
                         np.where(df['seeds_quality'] == 'Medium', 0.05, -0.05))
        
        # Calculate final yield with some randomness
        yield_multiplier = 1 + weather_effect + soil_effect + management_effect + quality_effect
        df['yield'] = base_yield * yield_multiplier * np.random.normal(1, 0.1, n_samples)
        
        # Ensure positive yields
        df['yield'] = np.maximum(df['yield'], base_yield * 0.3)
        
        return df
    
    def preprocess_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Preprocess agricultural data for machine learning.
        
        Args:
            df: Raw agricultural DataFrame
            
        Returns:
            Tuple of (processed_df, preprocessing_info)
        """
        processed_df = df.copy()
        preprocessing_info = {}
        
        # Handle categorical variables
        categorical_cols = ['crop', 'district', 'seeds_quality']
        
        for col in categorical_cols:
            if col in processed_df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    processed_df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(processed_df[col])
                else:
                    processed_df[f'{col}_encoded'] = self.label_encoders[col].transform(processed_df[col])
                
                preprocessing_info[f'{col}_classes'] = list(self.label_encoders[col].classes_)
        
        # Select numerical features for scaling
        numerical_cols = [
            'area_hectares', 'avg_temperature', 'rainfall_mm', 'humidity_percent',
            'sunshine_hours', 'soil_ph', 'soil_nitrogen', 'soil_phosphorus',
            'soil_potassium', 'organic_matter_percent', 'irrigation_frequency'
        ]
        
        # Add encoded categorical features
        encoded_cols = [f'{col}_encoded' for col in categorical_cols if col in df.columns]
        
        # Binary features (already 0/1)
        binary_cols = ['fertilizer_used', 'pesticide_used']
        
        # Combine all feature columns
        self.feature_columns = numerical_cols + encoded_cols + binary_cols
        
        # Create feature matrix
        feature_matrix = processed_df[self.feature_columns]
        
        # Handle missing values
        feature_matrix = feature_matrix.fillna(feature_matrix.mean())
        
        # Scale numerical features only
        numerical_features = processed_df[numerical_cols].fillna(processed_df[numerical_cols].mean())
        scaled_numerical = self.scaler.fit_transform(numerical_features)
        
        # Create final feature DataFrame
        final_features = pd.DataFrame(scaled_numerical, columns=numerical_cols, index=processed_df.index)
        
        # Add encoded and binary features
        for col in encoded_cols + binary_cols:
            if col in processed_df.columns:
                final_features[col] = processed_df[col]
        
        preprocessing_info.update({
            'feature_columns': self.feature_columns,
            'numerical_columns': numerical_cols,
            'encoded_columns': encoded_cols,
            'binary_columns': binary_cols,
            'scaler_mean': self.scaler.mean_.tolist(),
            'scaler_scale': self.scaler.scale_.tolist()
        })
        
        return final_features, preprocessing_info
    
    def prepare_prediction_data(self, input_data: Dict) -> np.ndarray:
        """
        Prepare single prediction input data.
        
        Args:
            input_data: Dictionary with input features
            
        Returns:
            Preprocessed feature array for prediction
        """
        # Create DataFrame from input
        df = pd.DataFrame([input_data])
        
        # Encode categorical variables
        for col, encoder in self.label_encoders.items():
            if col in df.columns:
                df[f'{col}_encoded'] = encoder.transform(df[col])
        
        # Select and order features
        feature_data = []
        
        for col in self.feature_columns:
            if col in df.columns:
                feature_data.append(df[col].iloc[0])
            else:
                feature_data.append(0)  # Default value for missing features
        
        feature_array = np.array(feature_data).reshape(1, -1)
        
        # Scale numerical features
        numerical_indices = [i for i, col in enumerate(self.feature_columns) 
                           if any(num_col in col for num_col in ['area_hectares', 'avg_temperature', 
                                                                'rainfall_mm', 'humidity_percent', 'sunshine_hours',
                                                                'soil_ph', 'soil_nitrogen', 'soil_phosphorus',
                                                                'soil_potassium', 'organic_matter_percent', 
                                                                'irrigation_frequency'])]
        
        if numerical_indices:
            feature_array[0, numerical_indices] = self.scaler.transform(
                feature_array[0, numerical_indices].reshape(1, -1)
            )
        
        return feature_array
    
    def get_feature_importance_info(self) -> Dict:
        """
        Get information about features for interpretation.
        
        Returns:
            Dictionary with feature information
        """
        return {
            'feature_columns': self.feature_columns,
            'categorical_mappings': {col: list(encoder.classes_) 
                                   for col, encoder in self.label_encoders.items()},
            'numerical_features': [col for col in self.feature_columns 
                                 if not any(cat in col for cat in ['_encoded', 'fertilizer_used', 'pesticide_used'])],
            'description': {
                'area_hectares': 'Cultivated area in hectares',
                'avg_temperature': 'Average temperature (°C)',
                'rainfall_mm': 'Total rainfall (mm)',
                'humidity_percent': 'Average humidity (%)',
                'sunshine_hours': 'Daily sunshine hours',
                'soil_ph': 'Soil pH level',
                'soil_nitrogen': 'Soil nitrogen content (kg/ha)',
                'soil_phosphorus': 'Soil phosphorus content (kg/ha)',
                'soil_potassium': 'Soil potassium content (kg/ha)',
                'organic_matter_percent': 'Soil organic matter (%)',
                'irrigation_frequency': 'Irrigation frequency per season',
                'fertilizer_used': 'Whether fertilizer was used (1=Yes, 0=No)',
                'pesticide_used': 'Whether pesticide was used (1=Yes, 0=No)'
            }
        }


if __name__ == "__main__":
    # Test the preprocessor
    processor = AgriculturalDataProcessor()
    
    # Create sample data
    sample_data = processor.create_sample_data(100)
    print("Sample data created:")
    print(sample_data.head())
    print(f"\nData shape: {sample_data.shape}")
    print(f"\nColumns: {sample_data.columns.tolist()}")
    
    # Preprocess the data
    features, info = processor.preprocess_data(sample_data)
    print(f"\nProcessed features shape: {features.shape}")
    print(f"Feature columns: {info['feature_columns']}")