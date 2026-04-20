import requests
import json
from typing import Dict, Any

class SimpleOllamaClient:
    def __init__(self, base_url="http://localhost:11434", model="llama2"):
        self.base_url = base_url
        self.model = model
    
    def is_available(self):
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """Generate text using Ollama"""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 256
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()["message"]["content"]
            else:
                return f"Error: {response.status_code} - {response.text}"
                
        except Exception as e:
            return f"Ollama error: {str(e)}"
    
    def analyze_building(self, building_data: Dict[str, Any]) -> str:
        """Analyze building data and provide recommendations"""
        system_prompt = """You are an expert building energy optimization AI. 
        Analyze building sensor data and provide specific, actionable recommendations 
        to reduce energy consumption while maintaining comfort."""
        
        prompt = f"""
        Analyze this building data and provide energy optimization suggestions:
        
        BUILDING DATA:
        {json.dumps(building_data, indent=2)}
        
        Provide your analysis in this format:
        1. **Current Status Summary**: Brief overview
        2. **Top 3 Energy Optimization Opportunities**: 
        3. **Immediate Actions** (can be done today):
        4. **Long-term Recommendations**:
        5. **Expected Savings Estimate**:
        """
        
        return self.generate(prompt, system_prompt)