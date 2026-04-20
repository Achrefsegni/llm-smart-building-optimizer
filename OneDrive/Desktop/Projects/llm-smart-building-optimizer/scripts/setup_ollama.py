#!/usr/bin/env python3
"""
Setup script for Ollama models and project initialization
"""
import subprocess
import sys
import time
import requests

def check_ollama_installed():
    """Check if Ollama is installed and running"""
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Ollama is installed")
            print(f"   Version: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        print("❌ Ollama is not installed")
        print("   Download from: https://ollama.ai/download")
        return False
    
    return False

def check_ollama_running():
    """Check if Ollama service is running"""
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            return True
    except:
        return False
    return False

def start_ollama_service():
    """Start Ollama service"""
    print("🚀 Starting Ollama service...")
    try:
        # Start Ollama in background
        subprocess.Popen(['ollama', 'serve'])
        time.sleep(5)  # Give it time to start
        
        # Check if started successfully
        if check_ollama_running():
            print("✅ Ollama service started successfully")
            return True
        else:
            print("❌ Failed to start Ollama service")
            return False
    except Exception as e:
        print(f"❌ Error starting Ollama: {e}")
        return False

def pull_ollama_models():
    """Pull required Ollama models"""
    models = [
        'llama2',        # Main model for agents
        'mistral',       # Alternative for comparison
        'neural-chat',   # For chat interactions
        'codellama'      # For any code-related tasks
    ]
    
    print("\n📥 Pulling Ollama models...")
    for model in models:
        print(f"\n📦 Pulling {model}...")
        try:
            result = subprocess.run(['ollama', 'pull', model], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"   ✅ {model} pulled successfully")
            else:
                print(f"   ❌ Failed to pull {model}: {result.stderr}")
        except Exception as e:
            print(f"   ❌ Error pulling {model}: {e}")

def create_project_structure():
    """Create project directory structure"""
    import os
    
    directories = [
        'src',
        'src/agents',
        'src/simulation',
        'src/data',
        'src/utils',
        'src/api',
        'config',
        'notebooks',
        'tests',
        'models',
        'models/predictive',
        'data',
        'data/raw',
        'data/processed',
        'docs',
        'scripts'
    ]
    
    print("\n📁 Creating project structure...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"   Created: {directory}")
    
    # Create empty __init__.py files
    for root, dirs, files in os.walk('src'):
        if '__init__.py' not in files:
            open(os.path.join(root, '__init__.py'), 'w').close()

def main():
    """Main setup function"""
    print("=" * 50)
    print("   Smart Building Optimizer - Setup Script")
    print("=" * 50)
    
    # Check Ollama installation
    if not check_ollama_installed():
        sys.exit(1)
    
    # Check if Ollama is running
    if not check_ollama_running():
        print("\n⚠️  Ollama service is not running")
        if input("Start Ollama service now? (y/n): ").lower() == 'y':
            if not start_ollama_service():
                sys.exit(1)
        else:
            print("Please start Ollama manually: 'ollama serve'")
            sys.exit(1)
    
    # Create project structure
    create_project_structure()
    
    # Pull models (optional)
    print("\n" + "=" * 50)
    print("Model Selection:")
    print("1. Pull all models (recommended for first time)")
    print("2. Pull only llama2 (faster)")
    print("3. Skip model pulling (use existing models)")
    
    choice = input("\nSelect option (1-3): ")
    
    if choice == '1':
        pull_ollama_models()
    elif choice == '2':
        print("\n📥 Pulling llama2...")
        subprocess.run(['ollama', 'pull', 'llama2'])
    
    print("\n" + "=" * 50)
    print("✅ Setup completed successfully!")
    print("\nNext steps:")
    print("1. Install Python dependencies: pip install -r requirements.txt")
    print("2. Run the simulation: python src/main.py")
    print("3. Start the API: uvicorn src.api.fastapi_app:app --reload")
    print("=" * 50)

if __name__ == "__main__":
    main()