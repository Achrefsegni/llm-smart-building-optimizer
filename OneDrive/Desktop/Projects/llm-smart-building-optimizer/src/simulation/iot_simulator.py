import asyncio
import random
from datetime import datetime, timedelta
from typing import Dict, Any, List
import pandas as pd
from faker import Faker

class IoTSimulator:
    def __init__(self, num_sensors=20):
        self.num_sensors = num_sensors
        self.faker = Faker()
        self.sensors = self._initialize_sensors()
        self.historical_data = []
        
    def _initialize_sensors(self):
        """Initialize simulated IoT sensors"""
        sensor_types = [
            'temperature', 'humidity', 'occupancy', 
            'energy_meter', 'light_level', 'co2_sensor',
            'motion_detector', 'window_sensor', 'door_sensor'
        ]
        
        sensors = []
        for i in range(self.num_sensors):
            sensor_type = random.choice(sensor_types)
            sensors.append({
                'id': f"sensor_{i:03d}",
                'type': sensor_type,
                'location': self.faker.bothify('Floor ?# Room ?##'),
                'unit': self._get_unit(sensor_type),
                'min_value': self._get_min_value(sensor_type),
                'max_value': self._get_max_value(sensor_type),
                'status': 'active'
            })
        
        return sensors
    
    def _get_unit(self, sensor_type):
        units = {
            'temperature': '°C',
            'humidity': '%',
            'occupancy': 'people',
            'energy_meter': 'kWh',
            'light_level': 'lux',
            'co2_sensor': 'ppm',
            'motion_detector': 'boolean',
            'window_sensor': 'boolean',
            'door_sensor': 'boolean'
        }
        return units.get(sensor_type, 'units')
    
    def generate_sensor_data(self) -> Dict[str, Any]:
        """Generate current sensor readings"""
        building_state = {
            'timestamp': datetime.now().isoformat(),
            'sensors': {},
            'zones': {},
            'summary': {}
        }
        
        # Generate data for each sensor
        for sensor in self.sensors:
            value = self._generate_sensor_value(sensor)
            building_state['sensors'][sensor['id']] = {
                **sensor,
                'value': value,
                'timestamp': building_state['timestamp']
            }
        
        # Create zone summaries
        building_state['zones'] = self._create_zone_summaries(building_state['sensors'])
        
        # Overall building summary
        building_state['summary'] = self._create_building_summary(building_state['zones'])
        
        # Store in historical data
        self.historical_data.append(building_state)
        if len(self.historical_data) > 1000:  # Keep last 1000 readings
            self.historical_data = self.historical_data[-1000:]
        
        return building_state
    
    def _generate_sensor_value(self, sensor):
        """Generate realistic sensor value"""
        sensor_type = sensor['type']
        
        if sensor_type == 'temperature':
            base = 22
            variation = random.uniform(-3, 3)
            time_of_day = datetime.now().hour
            if 14 <= time_of_day <= 18:  # Afternoon
                variation += 2
            elif 0 <= time_of_day <= 6:  # Night
                variation -= 2
            return round(base + variation, 1)
        
        elif sensor_type == 'occupancy':
            hour = datetime.now().hour
            if 9 <= hour <= 17:  # Business hours
                return random.randint(5, 50)
            else:
                return random.randint(0, 10)
        
        elif sensor_type == 'energy_meter':
            # Simulate energy consumption
            hour = datetime.now().hour
            base = 10
            if 8 <= hour <= 18:
                base += random.uniform(5, 20)
            return round(base + random.uniform(-2, 2), 2)
        
        elif sensor_type == 'light_level':
            hour = datetime.now().hour
            if 6 <= hour <= 18:
                return random.randint(300, 1000)  # Daylight
            else:
                return random.randint(0, 50)  # Night
        
        else:
            # Default random value within range
            return random.uniform(sensor['min_value'], sensor['max_value'])
    
    def _create_zone_summaries(self, sensors_data):
        """Summarize data by building zones"""
        zones = {}
        
        # Group sensors by floor/zone
        for sensor_id, data in sensors_data.items():
            location = data['location']
            zone = location.split(' Room')[0]  # Extract floor
            
            if zone not in zones:
                zones[zone] = {
                    'sensors': [],
                    'avg_temperature': 0,
                    'total_occupancy': 0,
                    'energy_consumption': 0,
                    'sensor_count': 0
                }
            
            zones[zone]['sensors'].append(sensor_id)
            zones[zone]['sensor_count'] += 1
            
            if data['type'] == 'temperature':
                zones[zone]['avg_temperature'] = (
                    zones[zone]['avg_temperature'] + data['value']
                ) / 2
            
            if data['type'] == 'occupancy':
                zones[zone]['total_occupancy'] += data['value']
            
            if data['type'] == 'energy_meter':
                zones[zone]['energy_consumption'] += data['value']
        
        return zones
    
    def get_historical_data(self, hours=24):
        """Get historical data for specified hours"""
        cutoff = datetime.now() - timedelta(hours=hours)
        historical = [d for d in self.historical_data 
                     if datetime.fromisoformat(d['timestamp']) > cutoff]
        
        return pd.DataFrame([d['summary'] for d in historical])