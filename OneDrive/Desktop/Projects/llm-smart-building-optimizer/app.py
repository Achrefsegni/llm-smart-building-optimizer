"""
Smart Building Energy Optimizer - Complete API
Run with: python app.py
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List
from agents.energy_agent import EnergyOptimizationAgent
from agents.predictive_agent import PredictiveMaintenanceAgent
import uvicorn
import random
from datetime import datetime, timedelta
import json
import requests


app = FastAPI(
    title="Smart Building Energy Optimizer API",
    description="LLM-powered multi-agent system for building energy optimization",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple Ollama Client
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

# Initialize Ollama client
ollama_client = SimpleOllamaClient()

class OptimizationRequest(BaseModel):
    building_data: Dict[str, Any] = None
    simulation: bool = True

class ReportRequest(BaseModel):
    start_date: str
    end_date: str
    report_type: str = "comprehensive"

# Mock data generator
def generate_building_state():
    """Generate simulated building sensor data"""
    now = datetime.now()
    
    return {
        "timestamp": now.isoformat(),
        "building": {
            "name": "EcoTower",
            "floors": 10,
            "total_area": 15000,
            "occupancy_rate": random.randint(30, 90),
            "energy_consumption_kwh": random.randint(800, 1200),
            "temperature_c": round(random.uniform(20, 25), 1),
            "humidity_percent": round(random.uniform(40, 60), 1),
            "co2_ppm": random.randint(400, 800),
            "light_level_lux": random.randint(300, 1000)
        },
        "zones": {
            "floor_1": {
                "occupancy": random.randint(5, 50),
                "temperature": round(random.uniform(20, 24), 1),
                "energy_usage": random.randint(50, 150)
            },
            "floor_2": {
                "occupancy": random.randint(10, 60),
                "temperature": round(random.uniform(21, 25), 1),
                "energy_usage": random.randint(60, 200)
            },
            "floor_3": {
                "occupancy": random.randint(8, 40),
                "temperature": round(random.uniform(19, 23), 1),
                "energy_usage": random.randint(40, 120)
            }
        },
        "equipment": {
            "hvac": {
                "status": "operational",
                "efficiency": random.randint(70, 95),
                "last_maintenance": "2024-01-15"
            },
            "lighting": {
                "status": "operational",
                "efficiency": random.randint(80, 98),
                "led_percentage": random.randint(60, 90)
            },
            "elevators": {
                "status": "operational",
                "efficiency": random.randint(85, 99),
                "maintenance_due": "2024-03-15"
            }
        }
    }

def generate_optimization_result(building_state):
    """Generate mock optimization results"""
    base_consumption = building_state["building"]["energy_consumption_kwh"]
    savings = random.randint(50, 200)
    
    return {
        "optimization_id": f"opt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "timestamp": datetime.now().isoformat(),
        "original_consumption_kwh": base_consumption,
        "optimized_consumption_kwh": base_consumption - savings,
        "energy_savings_kwh": savings,
        "cost_savings_usd": round(savings * 0.15, 2),
        "recommendations": [
            "Adjust HVAC setpoint by 2°C during low occupancy hours",
            "Dim lighting in unoccupied zones",
            "Shift non-essential equipment operation to off-peak hours",
            "Enable economizer mode for fresh air intake"
        ],
        "actions_taken": [
            "HVAC temperature setpoint adjusted",
            "Lighting schedule optimized",
            "Peak demand reduction activated"
        ]
    }

def generate_predictive_insights():
    """Generate mock predictive maintenance insights"""
    return {
        "timestamp": datetime.now().isoformat(),
        "equipment_health": {
            "hvac": {
                "health_score": random.randint(65, 95),
                "failure_probability": round(random.uniform(0.1, 0.3), 2),
                "maintenance_recommendation": random.choice([
                    "Schedule routine maintenance",
                    "Replace air filters",
                    "Check refrigerant levels"
                ]),
                "predicted_failure_date": (datetime.now() + timedelta(days=random.randint(30, 180))).strftime("%Y-%m-%d")
            },
            "lighting": {
                "health_score": random.randint(75, 98),
                "failure_probability": round(random.uniform(0.05, 0.2), 2),
                "maintenance_recommendation": "Monitor LED driver performance",
                "predicted_failure_date": (datetime.now() + timedelta(days=random.randint(180, 365))).strftime("%Y-%m-%d")
            },
            "elevators": {
                "health_score": random.randint(80, 99),
                "failure_probability": round(random.uniform(0.02, 0.15), 2),
                "maintenance_recommendation": "Inspect cables and safety systems",
                "predicted_failure_date": (datetime.now() + timedelta(days=random.randint(90, 270))).strftime("%Y-%m-%d")
            }
        },
        "alerts": [
            {
                "equipment": "HVAC Unit #3",
                "severity": "medium",
                "message": "Compressor efficiency decreased by 15%",
                "recommendation": "Schedule inspection"
            },
            {
                "equipment": "Lighting Zone B",
                "severity": "low",
                "message": "3 LED fixtures showing reduced output",
                "recommendation": "Replace during next maintenance"
            }
        ]
    }

@app.get("/")
async def root():
    return {
        "message": "Smart Building Energy Optimizer API",
        "version": "1.0.0",
        "description": "LLM-powered multi-agent system for building energy optimization and predictive maintenance",
        "endpoints": {
            "/": "This documentation",
            "/building-state": "Get current building state",
            "/optimize": "Run energy optimization",
            "/predictive": "Get predictive maintenance insights",
            "/report": "Generate optimization report",
            "/dashboard": "Get dashboard data",
            "/ollama-status": "Check Ollama LLM availability",
            "/llm-analysis": "Get AI-powered building analysis"
        },
        "status": "operational"
    }

@app.get("/building-state")
async def get_building_state():
    """Get current building state"""
    try:
        state = generate_building_state()
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "data": state
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/optimize")
async def optimize_energy(request: OptimizationRequest = None):
    """Run energy optimization cycle"""
    try:
        # Generate building state
        building_state = generate_building_state()
        
        # Generate optimization results
        result = generate_optimization_result(building_state)
        
        return {
            "status": "success",
            "message": "Energy optimization completed successfully",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/predictive")
async def get_predictive_insights():
    """Get predictive maintenance insights"""
    try:
        insights = generate_predictive_insights()
        
        return {
            "status": "success",
            "data": insights
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/report")
async def generate_report(request: ReportRequest):
    """Generate optimization report"""
    try:
        report = {
            "report_id": f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "period": {
                "start_date": request.start_date,
                "end_date": request.end_date
            },
            "summary": {
                "total_energy_savings_kwh": random.randint(500, 2000),
                "cost_savings_usd": round(random.uniform(75, 300), 2),
                "carbon_reduction_kg": random.randint(300, 1200),
                "equipment_uptime_percent": round(random.uniform(98.5, 99.9), 1)
            },
            "recommendations": [
                "Implement advanced HVAC scheduling for 15% additional savings",
                "Retrofit remaining fluorescent lights with LEDs",
                "Install occupancy sensors in low-traffic areas",
                "Consider solar panel installation on roof"
            ],
            "next_steps": [
                "Schedule maintenance for HVAC units",
                "Review lighting upgrade proposal",
                "Analyze peak demand patterns",
                "Update building automation system"
            ]
        }
        
        return {
            "status": "success",
            "data": report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard")
async def get_dashboard_data():
    """Get data for dashboard visualization"""
    try:
        # Generate time series data for the last 24 hours
        timestamps = [(datetime.now() - timedelta(hours=i)).strftime("%H:%M") 
                     for i in range(24, 0, -1)]
        
        dashboard_data = {
            "energy_consumption": {
                "labels": timestamps,
                "data": [random.randint(800, 1200) for _ in range(24)],
                "unit": "kWh"
            },
            "temperature": {
                "labels": timestamps,
                "data": [round(random.uniform(20, 25), 1) for _ in range(24)],
                "unit": "°C"
            },
            "occupancy": {
                "labels": timestamps,
                "data": [random.randint(30, 90) for _ in range(24)],
                "unit": "%"
            },
            "key_metrics": {
                "total_energy_saved_today_kwh": random.randint(50, 200),
                "cost_saved_today_usd": round(random.uniform(7.5, 30), 2),
                "equipment_efficiency": round(random.uniform(85, 95), 1),
                "occupancy_rate": random.randint(40, 80),
                "comfort_score": random.randint(75, 95)
            },
            "alerts": [
                {
                    "id": 1,
                    "type": "energy",
                    "message": "Peak energy consumption detected at 14:00",
                    "severity": "medium",
                    "timestamp": (datetime.now() - timedelta(hours=2)).isoformat()
                },
                {
                    "id": 2,
                    "type": "maintenance",
                    "message": "HVAC filter replacement due",
                    "severity": "low",
                    "timestamp": (datetime.now() - timedelta(days=1)).isoformat()
                }
            ]
        }
        
        return {
            "status": "success",
            "data": dashboard_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ollama-status")
async def get_ollama_status():
    """Check if Ollama is available"""
    is_available = ollama_client.is_available()
    
    if is_available:
        # Try to get available models
        try:
            response = requests.get("http://localhost:11434/api/tags")
            models = [model['name'] for model in response.json().get('models', [])]
        except:
            models = []
        
        return {
            "status": "available",
            "models": models,
            "default_model": "llama2",
            "message": "Ollama is ready for LLM operations"
        }
    else:
        return {
            "status": "unavailable",
            "message": "Ollama service not running. Please start with 'ollama serve'",
            "instruction": "Run 'ollama serve' in another terminal window"
        }

@app.get("/llm-analysis")
async def get_llm_analysis():
    """Get LLM-based building analysis"""
    try:
        # Generate building state
        building_state = generate_building_state()
        
        # Get LLM analysis
        if ollama_client.is_available():
            analysis = ollama_client.analyze_building(building_state)
            
            return {
                "status": "success",
                "llm_available": True,
                "building_data": building_state,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat()
            }
        else:
            # Fallback mock analysis
            mock_analysis = """
            1. **Current Status Summary**: Building operating at 75% efficiency
            2. **Top 3 Energy Optimization Opportunities**: 
               - HVAC optimization during off-peak hours
               - Lighting schedule adjustment
               - Equipment power management
            3. **Immediate Actions**: 
               - Adjust thermostat by 2°C during unoccupied hours
               - Enable daylight harvesting for lighting
            4. **Long-term Recommendations**:
               - Install smart sensors for occupancy detection
               - Consider solar panel installation
            5. **Expected Savings Estimate**: 15-20% reduction possible
            """
            
            return {
                "status": "success",
                "llm_available": False,
                "message": "Using mock analysis - Ollama not available",
                "building_data": building_state,
                "analysis": mock_analysis,
                "timestamp": datetime.now().isoformat(),
                "instruction": "Start Ollama with 'ollama serve' for real AI analysis"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "smart-building-optimizer",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    print("🚀 Starting Smart Building Energy Optimizer API...")
    print("🌐 API URL: http://localhost:8000")
    print("📚 Documentation: http://localhost:8000/docs")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8080)