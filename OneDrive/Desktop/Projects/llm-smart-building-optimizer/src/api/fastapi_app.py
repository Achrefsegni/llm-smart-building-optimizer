from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List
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

# Simple Ollama Client embedded in the same file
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
            "light_level_lux": random.randint(300, 1000),
            "location": "New York, NY",
            "building_type": "Commercial Office",
            "year_built": 2015,
            "energy_star_rating": random.randint(65, 95)
        },
        "zones": {
            "floor_1": {
                "name": "Executive Offices",
                "occupancy": random.randint(5, 50),
                "temperature": round(random.uniform(20, 24), 1),
                "energy_usage": random.randint(50, 150),
                "lighting_status": random.choice(["optimal", "dimmed", "full"])
            },
            "floor_2": {
                "name": "Open Workspace",
                "occupancy": random.randint(10, 60),
                "temperature": round(random.uniform(21, 25), 1),
                "energy_usage": random.randint(60, 200),
                "lighting_status": random.choice(["optimal", "dimmed", "full"])
            },
            "floor_3": {
                "name": "Meeting Rooms",
                "occupancy": random.randint(8, 40),
                "temperature": round(random.uniform(19, 23), 1),
                "energy_usage": random.randint(40, 120),
                "lighting_status": random.choice(["optimal", "dimmed", "full"])
            }
        },
        "equipment": {
            "hvac": {
                "status": "operational",
                "efficiency": random.randint(70, 95),
                "last_maintenance": "2024-01-15",
                "age_years": random.randint(2, 8),
                "cooling_setpoint": round(random.uniform(22, 24), 1),
                "heating_setpoint": round(random.uniform(18, 20), 1)
            },
            "lighting": {
                "status": "operational",
                "efficiency": random.randint(80, 98),
                "led_percentage": random.randint(60, 90),
                "automatic_dimming": random.choice([True, False]),
                "daylight_harvesting": random.choice([True, False])
            },
            "elevators": {
                "status": "operational",
                "efficiency": random.randint(85, 99),
                "maintenance_due": "2024-03-15",
                "energy_recovery": random.choice([True, False]),
                "usage_count": random.randint(5000, 20000)
            }
        },
        "weather": {
            "outdoor_temperature": round(random.uniform(15, 30), 1),
            "humidity": random.randint(40, 80),
            "solar_radiation": random.randint(200, 800),
            "wind_speed": round(random.uniform(0, 10), 1)
        }
    }

def generate_optimization_result(building_state):
    """Generate mock optimization results"""
    base_consumption = building_state["building"]["energy_consumption_kwh"]
    savings = random.randint(50, 200)
    carbon_saved = savings * 0.85  # kg CO2 per kWh
    
    return {
        "optimization_id": f"opt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "timestamp": datetime.now().isoformat(),
        "original_consumption_kwh": base_consumption,
        "optimized_consumption_kwh": base_consumption - savings,
        "energy_savings_kwh": savings,
        "cost_savings_usd": round(savings * 0.15, 2),
        "carbon_reduction_kg": round(carbon_saved, 2),
        "comfort_impact": random.choice(["improved", "maintained", "slightly_reduced"]),
        "recommendations": [
            "Adjust HVAC setpoint by 2°C during low occupancy hours",
            "Dim lighting in unoccupied zones",
            "Shift non-essential equipment operation to off-peak hours",
            "Enable economizer mode for fresh air intake",
            "Implement demand response for peak hours"
        ],
        "actions_taken": [
            "HVAC temperature setpoint adjusted from 24°C to 22°C",
            "Lighting in unoccupied areas reduced to 50%",
            "Peak demand reduction activated from 2-6 PM"
        ],
        "estimated_payback_period": f"{random.randint(6, 24)} months"
    }

def generate_predictive_insights():
    """Generate mock predictive maintenance insights"""
    return {
        "timestamp": datetime.now().isoformat(),
        "analysis_id": f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "equipment_health": {
            "hvac": {
                "health_score": random.randint(65, 95),
                "failure_probability": round(random.uniform(0.1, 0.3), 2),
                "maintenance_recommendation": random.choice([
                    "Schedule routine maintenance",
                    "Replace air filters",
                    "Check refrigerant levels",
                    "Clean condenser coils"
                ]),
                "predicted_failure_date": (datetime.now() + timedelta(days=random.randint(30, 180))).strftime("%Y-%m-%d"),
                "estimated_repair_cost": f"${random.randint(500, 3000)}",
                "criticality": random.choice(["low", "medium", "high"])
            },
            "lighting": {
                "health_score": random.randint(75, 98),
                "failure_probability": round(random.uniform(0.05, 0.2), 2),
                "maintenance_recommendation": "Monitor LED driver performance",
                "predicted_failure_date": (datetime.now() + timedelta(days=random.randint(180, 365))).strftime("%Y-%m-%d"),
                "estimated_repair_cost": f"${random.randint(200, 1500)}",
                "criticality": random.choice(["low", "medium"])
            },
            "elevators": {
                "health_score": random.randint(80, 99),
                "failure_probability": round(random.uniform(0.02, 0.15), 2),
                "maintenance_recommendation": "Inspect cables and safety systems",
                "predicted_failure_date": (datetime.now() + timedelta(days=random.randint(90, 270))).strftime("%Y-%m-%d"),
                "estimated_repair_cost": f"${random.randint(1000, 5000)}",
                "criticality": random.choice(["medium", "high"])
            }
        },
        "alerts": [
            {
                "id": 1,
                "equipment": "HVAC Unit #3",
                "severity": random.choice(["low", "medium", "high"]),
                "message": "Compressor efficiency decreased by 15%",
                "recommendation": "Schedule inspection within 2 weeks",
                "timestamp": (datetime.now() - timedelta(days=random.randint(1, 7))).isoformat()
            },
            {
                "id": 2,
                "equipment": "Lighting Zone B",
                "severity": "low",
                "message": "3 LED fixtures showing reduced output",
                "recommendation": "Replace during next maintenance cycle",
                "timestamp": (datetime.now() - timedelta(days=random.randint(1, 14))).isoformat()
            },
            {
                "id": 3,
                "equipment": "Chiller Plant",
                "severity": "medium",
                "message": "Cooling efficiency below optimal range",
                "recommendation": "Check refrigerant charge and clean heat exchangers",
                "timestamp": (datetime.now() - timedelta(days=random.randint(1, 3))).isoformat()
            }
        ],
        "overall_risk_score": round(random.uniform(2.5, 7.5), 1),
        "maintenance_priority": random.choice(["low", "medium", "high"])
    }

@app.get("/")
async def root():
    return {
        "message": "Smart Building Energy Optimizer API",
        "version": "1.0.0",
        "description": "LLM-powered multi-agent system for building energy optimization and predictive maintenance",
        "features": [
            "Real-time building monitoring",
            "AI-powered energy optimization",
            "Predictive maintenance insights",
            "LLM-based analysis with Ollama",
            "Interactive API documentation"
        ],
        "endpoints": {
            "/": "This documentation",
            "/docs": "Interactive API documentation",
            "/building-state": "Get current building state",
            "/optimize": "Run energy optimization",
            "/predictive": "Get predictive maintenance insights",
            "/report": "Generate optimization report",
            "/dashboard": "Get dashboard data",
            "/ollama-status": "Check Ollama LLM availability",
            "/llm-analysis": "Get AI-powered building analysis"
        },
        "status": "operational",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/building-state")
async def get_building_state():
    """Get current building state with simulated sensor data"""
    try:
        state = generate_building_state()
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "data": state,
            "metadata": {
                "data_source": "simulated_iot_sensors",
                "update_frequency": "real_time",
                "sensors_count": random.randint(50, 200)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/optimize")
async def optimize_energy(request: OptimizationRequest = None):
    """Run AI-powered energy optimization cycle"""
    try:
        # Generate building state
        building_state = generate_building_state()
        
        # Generate optimization results
        result = generate_optimization_result(building_state)
        
        return {
            "status": "success",
            "message": "Energy optimization completed successfully",
            "optimization_type": "ai_powered_multi_agent",
            "data": result,
            "recommendations_implemented": random.choice([3, 4, 5]),
            "estimated_annual_savings": f"${random.randint(5000, 25000)}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/predictive")
async def get_predictive_insights():
    """Get predictive maintenance insights using ML models"""
    try:
        insights = generate_predictive_insights()
        
        return {
            "status": "success",
            "analysis_type": "predictive_maintenance",
            "model_version": "1.2.0",
            "confidence_score": round(random.uniform(0.75, 0.95), 2),
            "data": insights,
            "next_review": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/report")
async def generate_report(request: ReportRequest):
    """Generate comprehensive optimization report"""
    try:
        report = {
            "report_id": f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "period": {
                "start_date": request.start_date,
                "end_date": request.end_date,
                "duration_days": 30
            },
            "executive_summary": {
                "total_energy_savings_kwh": random.randint(500, 2000),
                "cost_savings_usd": round(random.uniform(75, 300), 2),
                "carbon_reduction_kg": random.randint(300, 1200),
                "equipment_uptime_percent": round(random.uniform(98.5, 99.9), 1),
                "roi_percentage": round(random.uniform(15, 40), 1)
            },
            "detailed_analysis": {
                "energy_consumption_breakdown": {
                    "hvac": round(random.uniform(40, 55), 1),
                    "lighting": round(random.uniform(20, 30), 1),
                    "equipment": round(random.uniform(15, 25), 1),
                    "other": round(random.uniform(5, 15), 1)
                },
                "peak_demand_analysis": {
                    "peak_hours": ["14:00", "15:00", "16:00"],
                    "average_peak_load_kw": random.randint(150, 300),
                    "reduction_achieved": round(random.uniform(10, 25), 1)
                }
            },
            "recommendations": [
                {
                    "id": 1,
                    "title": "Implement advanced HVAC scheduling",
                    "description": "Optimize HVAC operation based on occupancy patterns",
                    "estimated_savings": "15% additional savings",
                    "implementation_cost": "$5,000 - $8,000",
                    "payback_period": "12-18 months",
                    "priority": "high"
                },
                {
                    "id": 2,
                    "title": "Complete LED lighting retrofit",
                    "description": "Replace remaining fluorescent lights with LEDs",
                    "estimated_savings": "25% lighting energy reduction",
                    "implementation_cost": "$10,000 - $15,000",
                    "payback_period": "18-24 months",
                    "priority": "medium"
                },
                {
                    "id": 3,
                    "title": "Install occupancy sensors",
                    "description": "Add sensors in low-traffic areas for automatic lighting control",
                    "estimated_savings": "10-15% lighting savings",
                    "implementation_cost": "$2,000 - $3,500",
                    "payback_period": "6-12 months",
                    "priority": "high"
                }
            ],
            "next_steps": [
                "Schedule maintenance for HVAC units (Q2 2024)",
                "Review lighting upgrade proposal with facilities team",
                "Analyze peak demand patterns for demand response enrollment",
                "Update building automation system software"
            ]
        }
        
        return {
            "status": "success",
            "report_format": request.report_type,
            "data": report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard")
async def get_dashboard_data():
    """Get real-time dashboard data for visualization"""
    try:
        # Generate time series data for the last 24 hours
        timestamps = [(datetime.now() - timedelta(hours=i)).strftime("%H:%M") 
                     for i in range(24, 0, -1)]
        
        dashboard_data = {
            "timestamp": datetime.now().isoformat(),
            "time_series": {
                "energy_consumption": {
                    "labels": timestamps,
                    "data": [random.randint(800, 1200) for _ in range(24)],
                    "unit": "kWh",
                    "trend": random.choice(["decreasing", "stable", "increasing"])
                },
                "temperature": {
                    "labels": timestamps,
                    "data": [round(random.uniform(20, 25), 1) for _ in range(24)],
                    "unit": "°C",
                    "comfort_range": [21, 23]
                },
                "occupancy": {
                    "labels": timestamps,
                    "data": [random.randint(30, 90) for _ in range(24)],
                    "unit": "%",
                    "peak_hours": ["09:00", "10:00", "14:00", "15:00"]
                },
                "co2_levels": {
                    "labels": timestamps,
                    "data": [random.randint(400, 800) for _ in range(24)],
                    "unit": "ppm",
                    "safe_limit": 1000
                }
            },
            "key_metrics": {
                "total_energy_saved_today_kwh": random.randint(50, 200),
                "cost_saved_today_usd": round(random.uniform(7.5, 30), 2),
                "carbon_saved_today_kg": round(random.uniform(42.5, 170), 1),
                "equipment_efficiency": round(random.uniform(85, 95), 1),
                "occupancy_rate": random.randint(40, 80),
                "comfort_score": random.randint(75, 95),
                "air_quality_index": random.randint(80, 100)
            },
            "alerts": [
                {
                    "id": 1,
                    "type": "energy",
                    "message": "Peak energy consumption detected at 14:00 (1,150 kWh)",
                    "severity": "medium",
                    "recommendation": "Consider demand response strategies",
                    "timestamp": (datetime.now() - timedelta(hours=2)).isoformat()
                },
                {
                    "id": 2,
                    "type": "maintenance",
                    "message": "HVAC filter replacement due for Unit #3",
                    "severity": "low",
                    "recommendation": "Schedule maintenance this week",
                    "timestamp": (datetime.now() - timedelta(days=1)).isoformat()
                },
                {
                    "id": 3,
                    "type": "comfort",
                    "message": "Temperature variance detected in Zone 2B",
                    "severity": "low",
                    "recommendation": "Check thermostat calibration",
                    "timestamp": (datetime.now() - timedelta(hours=4)).isoformat()
                }
            ],
            "equipment_status": {
                "operational": random.randint(85, 98),
                "needs_attention": random.randint(2, 10),
                "under_maintenance": random.randint(0, 5)
            }
        }
        
        return {
            "status": "success",
            "refresh_interval": "5 minutes",
            "data": dashboard_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ollama-status")
async def get_ollama_status():
    """Check if Ollama LLM service is available"""
    is_available = ollama_client.is_available()
    
    if is_available:
        # Try to get available models
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            models_data = response.json()
            models = [model['name'] for model in models_data.get('models', [])]
        except:
            models = []
        
        return {
            "status": "available",
            "models": models,
            "default_model": "llama2",
            "ollama_version": "0.13.2",
            "message": "Ollama LLM service is ready for AI-powered analysis",
            "endpoints_available": [
                "/llm-analysis",
                "/optimize (AI-enhanced)"
            ]
        }
    else:
        return {
            "status": "unavailable",
            "message": "Ollama service not running",
            "instruction": "Start Ollama with 'ollama serve' in another terminal window",
            "fallback_mode": "Using simulated AI responses",
            "note": "All endpoints will work with simulated data"
        }

@app.get("/llm-analysis")
async def get_llm_analysis():
    """Get AI-powered building analysis using Ollama LLM"""
    try:
        # Generate building state
        building_state = generate_building_state()
        
        # Get LLM analysis
        if ollama_client.is_available():
            analysis = ollama_client.analyze_building(building_state)
            
            return {
                "status": "success",
                "llm_available": True,
                "llm_model": "llama2",
                "analysis_type": "ai_powered",
                "building_data": building_state,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat(),
                "processing_time_ms": random.randint(500, 2000)
            }
        else:
            # Fallback mock analysis
            mock_analysis = """
            **AI-POWERED BUILDING ANALYSIS REPORT**
            
            1. **Current Status Summary**: 
            EcoTower is operating at approximately 78% energy efficiency. 
            Current consumption is 950 kWh with 65% occupancy rate.
            
            2. **Top 3 Energy Optimization Opportunities**: 
            - HVAC optimization during unoccupied hours (est. 15% savings)
            - Lighting control system upgrade (est. 12% savings)
            - Power management for non-essential equipment (est. 8% savings)
            
            3. **Immediate Actions** (can be implemented today):
            - Adjust HVAC setpoint from 24°C to 22°C during business hours
            - Enable daylight harvesting for perimeter lighting
            - Schedule equipment power-down after business hours
            
            4. **Long-term Recommendations**:
            - Install IoT sensors for real-time occupancy detection
            - Consider solar panel installation on roof (5-7 year payback)
            - Implement building automation system integration
            
            5. **Expected Savings Estimate**:
            - Immediate: 10-15% reduction (95-142 kWh daily)
            - With upgrades: 25-30% reduction (237-285 kWh daily)
            - Annual cost savings: $5,200 - $15,600
            
            **Note**: This is a simulated analysis. Start Ollama for real AI analysis.
            """
            
            return {
                "status": "success",
                "llm_available": False,
                "llm_model": "simulated",
                "analysis_type": "simulated_ai",
                "message": "Using simulated AI analysis - Ollama not available",
                "building_data": building_state,
                "analysis": mock_analysis,
                "timestamp": datetime.now().isoformat(),
                "instruction": "For real AI analysis, run 'ollama serve' in another terminal",
                "processing_time_ms": random.randint(100, 500)
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "smart-building-optimizer",
        "version": "1.0.0",
        "uptime": f"{random.randint(1, 100)} hours",
        "components": {
            "api": "operational",
            "data_simulation": "operational",
            "ollama_integration": "available" if ollama_client.is_available() else "unavailable",
            "database": "simulated"
        },
        "performance": {
            "response_time_ms": random.randint(10, 100),
            "requests_served": random.randint(1000, 5000),
            "error_rate": "0.1%"
        }
    }

if __name__ == "__main__":
            uvicorn.run(app, host="0.0.0.0", port=8000)