from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict, Any, List
from datetime import datetime, timedelta
import joblib
import os
from src.utils.llm_setup import OllamaLLM

class PredictiveMaintenanceAgent:
    def __init__(self, model_name="llama2"):
        self.llm_wrapper = OllamaLLM(model_name=model_name)
        self.llm = self.llm_wrapper.llm
        self.models = {}
        self.scalers = {}
        self._initialize_models()
        self.equipment_history = {}
        
    def _initialize_models(self):
        """Initialize ML models for different equipment types"""
        model_dir = "models/predictive"
        os.makedirs(model_dir, exist_ok=True)
        
        # Try to load existing models, else create new ones
        for equipment in ['hvac', 'lighting', 'elevator', 'plumbing', 'electrical']:
            model_path = f"{model_dir}/{equipment}_model.pkl"
            scaler_path = f"{model_dir}/{equipment}_scaler.pkl"
            
            if os.path.exists(model_path) and os.path.exists(scaler_path):
                self.models[equipment] = joblib.load(model_path)
                self.scalers[equipment] = joblib.load(scaler_path)
            else:
                # Create and train a simple model with synthetic data
                self.models[equipment] = RandomForestRegressor(n_estimators=50, random_state=42)
                self.scalers[equipment] = StandardScaler()
                
                # Generate synthetic training data
                X_train, y_train = self._generate_training_data(equipment)
                X_train_scaled = self.scalers[equipment].fit_transform(X_train)
                self.models[equipment].fit(X_train_scaled, y_train)
                
                # Save models
                joblib.dump(self.models[equipment], model_path)
                joblib.dump(self.scalers[equipment], scaler_path)
    
    def _generate_training_data(self, equipment_type, n_samples=1000):
        """Generate synthetic training data for equipment"""
        np.random.seed(42)
        
        if equipment_type == 'hvac':
            # Features: age, runtime, maintenance_count, outdoor_temp, indoor_temp
            X = np.column_stack([
                np.random.uniform(0, 10, n_samples),  # age_years
                np.random.uniform(1000, 10000, n_samples),  # runtime_hours
                np.random.poisson(3, n_samples),  # maintenance_count
                np.random.uniform(10, 35, n_samples),  # outdoor_temp
                np.random.uniform(18, 26, n_samples)  # indoor_temp
            ])
            # Target: efficiency (0-100%)
            y = 100 - (X[:, 0] * 2 + X[:, 1] / 1000 + X[:, 2] * 5)
            y = np.clip(y, 0, 100)
            
        elif equipment_type == 'lighting':
            X = np.column_stack([
                np.random.uniform(0, 5, n_samples),  # age_years
                np.random.uniform(5000, 50000, n_samples),  # usage_hours
                np.random.uniform(0, 10, n_samples),  # voltage_variation
                np.random.uniform(0, 1, n_samples),  # dimming_cycles
            ])
            y = 100 - (X[:, 0] * 5 + X[:, 1] / 1000 + X[:, 2] * 2 + X[:, 3] * 3)
            y = np.clip(y, 0, 100)
            
        else:  # generic equipment
            X = np.random.randn(n_samples, 5)
            y = 80 + np.random.randn(n_samples) * 10
            y = np.clip(y, 0, 100)
        
        return X, y
    
    def predict_equipment_health(self, equipment_data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict equipment health and maintenance needs"""
        predictions = {}
        
        for equipment_id, data in equipment_data.items():
            equipment_type = data.get('type', 'generic')
            
            if equipment_type in self.models:
                try:
                    # Prepare features
                    features = self._extract_features(data, equipment_type)
                    features_scaled = self.scalers[equipment_type].transform([features])
                    
                    # Predict health score
                    health_score = self.models[equipment_type].predict(features_scaled)[0]
                    health_score = max(0, min(100, health_score))
                    
                    # Calculate failure probability
                    failure_prob = self._calculate_failure_probability(health_score, data)
                    
                    # Generate insights using LLM
                    insights = self._generate_llm_insights(data, health_score, failure_prob)
                    
                    predictions[equipment_id] = {
                        'equipment_type': equipment_type,
                        'health_score': round(health_score, 1),
                        'failure_probability': round(failure_prob, 3),
                        'criticality': self._determine_criticality(equipment_type, failure_prob),
                        'maintenance_recommendation': self._generate_maintenance_recommendation(
                            health_score, failure_prob, data
                        ),
                        'predicted_remaining_life_days': self._predict_remaining_life(
                            health_score, data
                        ),
                        'next_maintenance_date': self._calculate_next_maintenance(
                            health_score, data
                        ),
                        'cost_estimate': self._estimate_maintenance_cost(equipment_type, health_score),
                        'llm_insights': insights
                    }
                    
                    # Store in history for trend analysis
                    self._update_equipment_history(equipment_id, predictions[equipment_id])
                    
                except Exception as e:
                    predictions[equipment_id] = {
                        'error': str(e),
                        'health_score': 50,  # Default
                        'failure_probability': 0.5
                    }
        
        # Add overall building health summary
        predictions['building_summary'] = self._generate_building_summary(predictions)
        
        return predictions
    
    def _extract_features(self, data, equipment_type):
        """Extract features from equipment data"""
        base_features = [
            data.get('age_years', 0),
            data.get('runtime_hours', 0),
            data.get('maintenance_count', 0),
            data.get('error_count', 0),
            data.get('last_maintenance_days', 365)
        ]
        
        if equipment_type == 'hvac':
            base_features.extend([
                data.get('outdoor_temperature', 20),
                data.get('indoor_temperature', 22),
                data.get('humidity', 50)
            ])
        elif equipment_type == 'lighting':
            base_features.extend([
                data.get('voltage', 220),
                data.get('brightness', 100),
                data.get('usage_cycles', 0)
            ])
        
        # Pad with zeros if needed
        while len(base_features) < 8:
            base_features.append(0)
        
        return np.array(base_features[:8])  # Use first 8 features
    
    def _generate_llm_insights(self, data, health_score, failure_prob):
        """Generate natural language insights using Ollama"""
        prompt = f"""
        You are a predictive maintenance expert analyzing equipment data.
        
        Equipment: {data.get('name', 'Unknown')}
        Type: {data.get('type', 'Unknown')}
        Health Score: {health_score}/100
        Failure Probability: {failure_prob:.1%}
        Age: {data.get('age_years', 0)} years
        Runtime: {data.get('runtime_hours', 0)} hours
        
        Provide 3 key insights and 2 recommendations:
        1. 
        2. 
        3. 
        
        Recommendations:
        1. 
        2. 
        """
        
        try:
            response = self.llm.invoke(prompt)
            return response
        except:
            return "LLM insights unavailable. Focus on data-driven metrics."