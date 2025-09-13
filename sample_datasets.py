"""
Generate sample datasets for crop yield prediction.

This module creates realistic sample datasets that can be used for
testing, demonstration, and initial model training.
"""

import pandas as pd
import numpy as np
import os
import json
from typing import Dict, List
from preprocessor import AgriculturalDataProcessor


def create_odisha_crop_dataset(n_samples: int = 5000, save_path: str = None) -> pd.DataFrame:
    """
    Create a comprehensive sample dataset for Odisha agriculture.
    
    Args:
        n_samples: Number of samples to generate
        save_path: Path to save the dataset (optional)
        
    Returns:
        DataFrame with sample agricultural data
    """
    processor = AgriculturalDataProcessor()
    dataset = processor.create_sample_data(n_samples)
    
    # Add some additional realistic variations
    np.random.seed(42)
    
    # Add year variations affecting yield
    dataset['year_effect'] = np.where(
        dataset['year'] >= 2020,
        np.random.normal(1.05, 0.02, n_samples),  # Slight improvement in recent years
        np.random.normal(1.0, 0.02, n_samples)
    )
    
    # Adjust yield based on year effect
    dataset['yield'] = dataset['yield'] * dataset['year_effect']
    
    # Add seasonal variation (kharif/rabi)
    dataset['season'] = np.random.choice(['Kharif', 'Rabi'], n_samples, p=[0.7, 0.3])
    
    # Adjust crops by season (Rice is mainly Kharif, Wheat is Rabi)
    dataset.loc[(dataset['season'] == 'Rabi') & (dataset['crop'] == 'Rice'), 'crop'] = 'Wheat'
    dataset.loc[(dataset['season'] == 'Kharif') & (dataset['crop'] == 'Wheat'), 'crop'] = 'Rice'
    
    # Add farmer experience level
    dataset['farmer_experience_years'] = np.random.randint(1, 40, n_samples)
    
    # Add land ownership type
    dataset['land_ownership'] = np.random.choice(
        ['Owned', 'Leased', 'Sharecropped'], 
        n_samples, 
        p=[0.6, 0.25, 0.15]
    )
    
    # Add water source
    dataset['water_source'] = np.random.choice(
        ['Rain-fed', 'Tube-well', 'Canal', 'Pond'], 
        n_samples, 
        p=[0.4, 0.3, 0.2, 0.1]
    )
    
    # Clean up temporary columns
    dataset = dataset.drop(['year_effect'], axis=1)
    
    # Round numerical columns for better presentation
    numerical_columns = [
        'area_hectares', 'avg_temperature', 'rainfall_mm', 'humidity_percent',
        'sunshine_hours', 'soil_ph', 'organic_matter_percent', 'yield'
    ]
    
    for col in numerical_columns:
        dataset[col] = dataset[col].round(2)
    
    # Round integer columns
    integer_columns = [
        'soil_nitrogen', 'soil_phosphorus', 'soil_potassium', 'irrigation_frequency'
    ]
    
    for col in integer_columns:
        dataset[col] = dataset[col].round().astype(int)
    
    if save_path:
        dataset.to_csv(save_path, index=False)
        print(f"Dataset saved to {save_path}")
    
    return dataset


def create_test_scenarios() -> List[Dict]:
    """
    Create specific test scenarios for demonstration.
    
    Returns:
        List of test scenario dictionaries
    """
    scenarios = [
        {
            'name': 'High Yield Rice Farm',
            'description': 'Well-managed rice farm with optimal conditions',
            'data': {
                'crop': 'Rice',
                'district': 'Cuttack',
                'area_hectares': 5.0,
                'avg_temperature': 27.5,
                'rainfall_mm': 1400,
                'humidity_percent': 80,
                'sunshine_hours': 7,
                'soil_ph': 6.8,
                'soil_nitrogen': 350,
                'soil_phosphorus': 45,
                'soil_potassium': 250,
                'organic_matter_percent': 3.5,
                'irrigation_frequency': 12,
                'fertilizer_used': 1,
                'pesticide_used': 1,
                'seeds_quality': 'High'
            }
        },
        {
            'name': 'Low Input Farming',
            'description': 'Small farmer with limited resources and inputs',
            'data': {
                'crop': 'Maize',
                'district': 'Mayurbhanj',
                'area_hectares': 1.5,
                'avg_temperature': 30,
                'rainfall_mm': 800,
                'humidity_percent': 65,
                'sunshine_hours': 8,
                'soil_ph': 6.2,
                'soil_nitrogen': 180,
                'soil_phosphorus': 20,
                'soil_potassium': 120,
                'organic_matter_percent': 1.8,
                'irrigation_frequency': 4,
                'fertilizer_used': 0,
                'pesticide_used': 0,
                'seeds_quality': 'Medium'
            }
        },
        {
            'name': 'Drought Affected Area',
            'description': 'Farm affected by drought with low rainfall',
            'data': {
                'crop': 'Cotton',
                'district': 'Balasore',
                'area_hectares': 3.0,
                'avg_temperature': 32,
                'rainfall_mm': 400,
                'humidity_percent': 55,
                'sunshine_hours': 9,
                'soil_ph': 7.2,
                'soil_nitrogen': 220,
                'soil_phosphorus': 25,
                'soil_potassium': 180,
                'organic_matter_percent': 2.0,
                'irrigation_frequency': 15,
                'fertilizer_used': 1,
                'pesticide_used': 1,
                'seeds_quality': 'High'
            }
        },
        {
            'name': 'Optimal Wheat Farming',
            'description': 'Well-managed wheat farm in good conditions',
            'data': {
                'crop': 'Wheat',
                'district': 'Sambalpur',
                'area_hectares': 4.2,
                'avg_temperature': 24,
                'rainfall_mm': 600,
                'humidity_percent': 70,
                'sunshine_hours': 6.5,
                'soil_ph': 7.0,
                'soil_nitrogen': 320,
                'soil_phosphorus': 40,
                'soil_potassium': 200,
                'organic_matter_percent': 2.8,
                'irrigation_frequency': 8,
                'fertilizer_used': 1,
                'pesticide_used': 1,
                'seeds_quality': 'High'
            }
        },
        {
            'name': 'Sugarcane Plantation',
            'description': 'Large sugarcane plantation with intensive management',
            'data': {
                'crop': 'Sugarcane',
                'district': 'Ganjam',
                'area_hectares': 15.0,
                'avg_temperature': 28,
                'rainfall_mm': 1200,
                'humidity_percent': 85,
                'sunshine_hours': 7,
                'soil_ph': 6.5,
                'soil_nitrogen': 400,
                'soil_phosphorus': 50,
                'soil_potassium': 300,
                'organic_matter_percent': 4.0,
                'irrigation_frequency': 20,
                'fertilizer_used': 1,
                'pesticide_used': 1,
                'seeds_quality': 'High'
            }
        }
    ]
    
    return scenarios


def create_district_statistics() -> Dict:
    """
    Create sample statistics for different districts in Odisha.
    
    Returns:
        Dictionary with district-wise agricultural statistics
    """
    districts = [
        'Cuttack', 'Khorda', 'Puri', 'Ganjam', 'Mayurbhanj',
        'Balasore', 'Sambalpur', 'Angul', 'Dhenkanal', 'Koraput'
    ]
    
    statistics = {}
    
    for district in districts:
        statistics[district] = {
            'total_agricultural_area_hectares': np.random.randint(50000, 200000),
            'main_crops': np.random.choice(['Rice', 'Wheat', 'Maize', 'Cotton'], 3, replace=False).tolist(),
            'average_rainfall_mm': np.random.randint(800, 1600),
            'average_temperature_celsius': round(np.random.uniform(25, 30), 1),
            'soil_types': np.random.choice(['Alluvial', 'Laterite', 'Red', 'Sandy'], 2, replace=False).tolist(),
            'irrigation_coverage_percent': round(np.random.uniform(40, 80), 1),
            'average_farm_size_hectares': round(np.random.uniform(1.2, 3.5), 1)
        }
    
    return statistics


def save_sample_data_files(output_dir: str = "sample_data"):
    """
    Save all sample data files to the specified directory.
    
    Args:
        output_dir: Directory to save sample data files
    """
    # Create output directory if it doesn't exist
    current_dir = os.path.dirname(__file__)
    full_output_dir = os.path.join(current_dir, output_dir)
    os.makedirs(full_output_dir, exist_ok=True)
    
    print(f"Creating sample data files in {full_output_dir}...")
    
    # Create main dataset
    dataset_path = os.path.join(full_output_dir, "odisha_crop_data.csv")
    dataset = create_odisha_crop_dataset(n_samples=2000, save_path=dataset_path)
    
    # Create test scenarios
    scenarios = create_test_scenarios()
    scenarios_path = os.path.join(full_output_dir, "test_scenarios.json")
    with open(scenarios_path, 'w') as f:
        json.dump(scenarios, f, indent=2)
    print(f"Test scenarios saved to {scenarios_path}")
    
    # Create district statistics
    district_stats = create_district_statistics()
    stats_path = os.path.join(full_output_dir, "district_statistics.json")
    with open(stats_path, 'w') as f:
        json.dump(district_stats, f, indent=2)
    print(f"District statistics saved to {stats_path}")
    
    # Create data summary
    summary = {
        'total_records': len(dataset),
        'crops': dataset['crop'].value_counts().to_dict(),
        'districts': dataset['district'].value_counts().to_dict(),
        'year_range': [int(dataset['year'].min()), int(dataset['year'].max())],
        'yield_statistics': {
            'mean': round(dataset['yield'].mean(), 2),
            'std': round(dataset['yield'].std(), 2),
            'min': round(dataset['yield'].min(), 2),
            'max': round(dataset['yield'].max(), 2)
        },
        'features': list(dataset.columns)
    }
    
    summary_path = os.path.join(full_output_dir, "data_summary.json")
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"Data summary saved to {summary_path}")
    
    print("\nSample data files created successfully!")
    print(f"Main dataset: {dataset_path} ({len(dataset)} records)")
    print(f"Test scenarios: {scenarios_path} ({len(scenarios)} scenarios)")
    print(f"District stats: {stats_path}")
    print(f"Data summary: {summary_path}")


if __name__ == "__main__":
    # Generate all sample data files
    save_sample_data_files()
    
    # Show some basic statistics
    processor = AgriculturalDataProcessor()
    sample_data = processor.create_sample_data(100)
    
    print("\nSample Data Overview:")
    print(f"Dataset shape: {sample_data.shape}")
    print(f"Columns: {list(sample_data.columns)}")
    print("\nCrop distribution:")
    print(sample_data['crop'].value_counts())
    print("\nYield statistics:")
    print(sample_data['yield'].describe())