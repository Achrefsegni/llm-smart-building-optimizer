import asyncio
import yaml
from datetime import datetime
from typing import Dict, Any
import logging
import sys
import os

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.energy_agent import EnergyOptimizationAgent
from src.agents.predictive_agent import PredictiveMaintenanceAgent
from src.agents.nlp_reporting_agent import NLPReportingAgent
from src.simulation.iot_simulator import IoTSimulator
from src.utils.logger import setup_logger
from src.data.database import EnergyDatabase
from src.utils.llm_setup import OllamaLLM

class SmartBuildingOptimizer:
    def __init__(self, config_path="config/settings.yaml"):
        self.logger = setup_logger(__name__)
        
        # Check Ollama availability
        self._check_ollama()
        
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.simulator = IoTSimulator(
            num_sensors=self.config.get('simulation', {}).get('num_sensors', 20)
        )
        
        # Get model from config or use default
        model_name = self.config.get('agents', {}).get('model', 'llama2')
        
        self.agents = {
            'energy': EnergyOptimizationAgent(model_name=model_name),
            'predictive': PredictiveMaintenanceAgent(model_name=model_name),
            'reporting': NLPReportingAgent(model_name=model_name)
        }
        
        self.database = EnergyDatabase() if self.config.get('use_database', False) else None
        
        self.optimization_history = []
        self.max_history = 1000
        
        self.logger.info("✅ Smart Building Optimizer initialized")
        self.logger.info(f"   Using model: {model_name}")
        self.logger.info(f"   Sensors: {self.simulator.num_sensors}")
        
    def _check_ollama(self):
        """Check if Ollama is available"""
        try:
            models = OllamaLLM.get_available_models()
            if not models:
                self.logger.warning("⚠️  No Ollama models found. Please run: ollama pull llama2")
            else:
                self.logger.info(f"📦 Available Ollama models: {', '.join(models)}")
        except:
            self.logger.error("❌ Ollama service not running. Please start: ollama serve")
            sys.exit(1)
    
    def _load_config(self, config_path):
        """Load configuration file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            self.logger.warning(f"Config file {config_path} not found, using defaults")
            return {
                'simulation': {'num_sensors': 20},
                'agents': {'model': 'llama2'},
                'optimization': {'interval': 300}
            }