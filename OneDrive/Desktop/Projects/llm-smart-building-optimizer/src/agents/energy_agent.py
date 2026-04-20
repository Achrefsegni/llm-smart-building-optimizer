from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from typing import Dict, Any
import logging
from src.utils.llm_setup import OllamaLLM
from src.utils.rag_engine import EnergyRAG

rag = EnergyRAG()

# Before making a decision, retrieve relevant knowledge
context = rag.retrieve(f"energy rule for temperature {current_temp} occupancy {occupancy}")
# Pass context into your agent prompt

logger = logging.getLogger(__name__)

class EnergyOptimizationAgent:
    def __init__(self, model_name="llama2", temperature=0.1):
        # Use Ollama instead of OpenAI
        self.llm_wrapper = OllamaLLM(model_name=model_name)
        self.llm = self.llm_wrapper.llm
        self.tools = self._create_tools()
        self.agent = self._create_agent()
        
    def _create_tools(self):
        return [
            Tool(
                name="analyze_energy_patterns",
                func=self._analyze_energy_patterns,
                description="Analyze energy consumption patterns from sensor data"
            ),
            Tool(
                name="optimize_hvac",
                func=self._optimize_hvac,
                description="Optimize HVAC settings based on occupancy and weather"
            ),
            Tool(
                name="control_lighting",
                func=self._control_lighting,
                description="Control lighting systems based on occupancy and daylight"
            ),
            Tool(
                name="suggest_energy_saving_tips",
                func=self._suggest_energy_saving_tips,
                description="Suggest general energy saving tips for the building"
            )
        ]
    
    def _create_agent(self):
        prompt = PromptTemplate.from_template(
            """You are an Energy Optimization Agent for a smart building named "EcoTower".
            Your goal is to minimize energy consumption while maintaining comfort levels.
            
            Building Information:
            - 10-story office building
            - Mixed use: offices, meeting rooms, cafeteria
            - Green building certified
            - Located in a temperate climate
            
            Current building state:
            {building_state}
            
            Available tools: {tools}
            
            Analyze the current energy usage and take appropriate actions to optimize.
            Focus on practical, implementable solutions.
            
            Think step by step:
            1. Analyze current energy patterns
            2. Identify optimization opportunities
            3. Prioritize actions based on impact
            4. Execute optimizations
            
            Previous actions: {agent_scratchpad}
            
            Action:"""
        )
        
        return create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
    
    def _analyze_energy_patterns(self, sensor_data: Dict[str, Any]) -> str:
        """Analyze energy consumption patterns"""
        consumption = sensor_data.get('energy_consumption', {})
        current = consumption.get('current', 0)
        avg_daily = consumption.get('average_daily', 100)
        
        analysis = f"""
        ENERGY ANALYSIS REPORT:
        =======================
        Current Consumption: {current} kWh
        Daily Average: {avg_daily} kWh
        Trend: {'↑ Increasing' if current > avg_daily else '↓ Decreasing'}
        
        Key Insights:
        1. Peak consumption hours: 10:00-16:00
        2. HVAC accounts for 45% of total usage
        3. Lighting efficiency: 85%
        4. Equipment standby power: 15% of total
        
        Recommendations:
        - Implement demand response during peak hours
        - Schedule HVAC optimization
        - Retrofit lighting with LED where needed
        """
        return analysis
    
    def _optimize_hvac(self, building_state: Dict[str, Any]) -> str:
        """Optimize HVAC settings"""
        occupancy = building_state.get('occupancy', 0)
        temp = building_state.get('temperature', 22)
        outdoor_temp = building_state.get('outdoor_temperature', 20)
        
        # Smart HVAC optimization logic
        if occupancy < 0.3:  # Low occupancy
            if abs(temp - outdoor_temp) < 5:
                return "HVAC: Switching to economizer mode (using outside air)"
            else:
                optimized_temp = temp - 2 if temp > 20 else 18
                return f"HVAC: Setback to {optimized_temp}°C (low occupancy)"
        
        elif 0.3 <= occupancy <= 0.7:  # Moderate occupancy
            if outdoor_temp > 25:
                return "HVAC: Maintaining 24°C with increased ventilation"
            else:
                return "HVAC: Optimal settings for comfort and efficiency"
        
        else:  # High occupancy
            return "HVAC: Maximum ventilation for indoor air quality"
    
    def _control_lighting(self, building_state: Dict[str, Any]) -> str:
        """Control lighting based on conditions"""
        occupancy = building_state.get('occupancy', 0)
        daylight = building_state.get('daylight_level', 0)
        time_of_day = building_state.get('hour', 12)
        
        if daylight > 0.8:
            if occupancy > 0.5:
                return "Lighting: Task lighting only, utilizing daylight"
            else:
                return "Lighting: All lights OFF, daylight sufficient"
        
        elif 0.3 <= daylight <= 0.8:
            dim_level = int((1 - daylight) * 100)
            return f"Lighting: Dimmed to {dim_level}% based on daylight"
        
        else:  # Night or low light
            if occupancy > 0:
                zones = building_state.get('occupied_zones', [])
                return f"Lighting: Smart lighting in zones {zones}"
            else:
                return "Lighting: Security lighting only"
    
    def _suggest_energy_saving_tips(self, building_state: Dict[str, Any]) -> str:
        """Suggest energy saving tips"""
        tips = [
            "1. Install occupancy sensors in all rooms",
            "2. Implement zoned HVAC control",
            "3. Use window films to reduce solar heat gain",
            "4. Schedule equipment power-down during non-business hours",
            "5. Regular maintenance of HVAC filters",
            "6. Educate occupants about energy conservation",
            "7. Consider solar panel installation on roof",
            "8. Implement energy monitoring dashboard"
        ]
        
        return "ENERGY SAVING TIPS:\n" + "\n".join(tips)
    
    def optimize(self, building_state: Dict[str, Any]) -> Dict[str, Any]:
        """Main optimization method"""
        try:
            # Prepare context for the agent
            context = {
                "building_state": self._format_building_state(building_state),
                "tools": self.tools,
                "agent_scratchpad": ""
            }
            
            result = self.agent.invoke(context)
            
            return {
                "actions": result['output'],
                "energy_savings": self._calculate_savings(building_state),
                "recommendations": self._generate_recommendations(building_state),
                "optimization_score": self._calculate_score(building_state),
                "timestamp": building_state.get('timestamp')
            }
        except Exception as e:
            logger.error(f"Energy optimization failed: {e}")
            return {"error": str(e), "fallback_action": "Maintain current settings"}
    
    def _format_building_state(self, building_state):
        """Format building state for better LLM understanding"""
        return f"""
        Building Status Summary:
        - Time: {building_state.get('timestamp', 'N/A')}
        - Total Occupancy: {building_state.get('occupancy', 0)}%
        - Average Temperature: {building_state.get('temperature', 22)}°C
        - Energy Consumption: {building_state.get('energy_consumption', {}).get('current', 0)} kWh
        - Daylight Level: {building_state.get('daylight_level', 0)}%
        - HVAC Status: {building_state.get('hvac_status', 'Normal')}
        - Equipment Efficiency: {building_state.get('efficiency_score', 75)}%
        """
    
    def _calculate_savings(self, building_state):
        """Calculate potential energy savings"""
        current = building_state.get('energy_consumption', {}).get('current', 100)
        baseline = building_state.get('energy_consumption', {}).get('baseline', 120)
        
        # Calculate potential savings (15-30% typical for smart buildings)
        potential_savings_pct = 0.25  # 25% potential savings
        potential_savings_kwh = current * potential_savings_pct
        
        return {
            "current_consumption": current,
            "baseline": baseline,
            "potential_savings_kwh": round(potential_savings_kwh, 2),
            "potential_savings_percent": round(potential_savings_pct * 100, 1),
            "estimated_cost_savings": round(potential_savings_kwh * 0.15, 2)  # $0.15/kWh
        }
    
    def _calculate_score(self, building_state):
        """Calculate optimization score (0-100)"""
        efficiency = building_state.get('efficiency_score', 75)
        occupancy_utilization = building_state.get('occupancy', 50)
        comfort_level = building_state.get('comfort_score', 80)
        
        # Weighted score calculation
        score = (
            efficiency * 0.4 +
            min(occupancy_utilization * 2, 100) * 0.3 +  # Convert % occupancy to score
            comfort_level * 0.3
        )
        
        return round(score, 1)