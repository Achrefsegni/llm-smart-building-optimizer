# LLM-Powered Smart Building Energy Optimiser

Multi-agent AI system for autonomous energy optimisation in smart buildings, 
built with LangChain, FastAPI, and simulated IoT sensor data.

## Overview

This project simulates a smart building environment where autonomous LLM-based 
agents monitor sensor data in real time, detect energy waste, and take corrective 
actions — reducing simulated energy consumption by 20%.

## Architecture

- **Energy Agent** — monitors consumption and triggers optimisation actions
- **Predictive Agent** — forecasts future energy demand based on sensor trends
- **IoT Simulator** — generates realistic building sensor data (temperature, 
  humidity, occupancy, power usage)
- **FastAPI Backend** — exposes REST endpoints for agent interaction
- **Streamlit Dashboard** — real-time visualisation of sensor data and agent decisions

## Tech Stack

- Python, LangChain, FastAPI, Streamlit
- Ollama (local LLM inference)
- Docker, docker-compose
- Simulated IoT sensor pipeline

## Run Locally

```bash
git clone https://github.com/Achrefsegni/llm-smart-building-optimizer.git
cd llm-smart-building-optimizer
pip install -r requirements.txt
python run_project.py
```

## Results

Autonomous agents reduced simulated energy waste by **20%** through real-time 
monitoring and intelligent load-balancing decisions.

## Author

**Achref Segni** · [LinkedIn](https://linkedin.com/in/achref-segni) · 
[GitHub](https://github.com/Achrefsegni)