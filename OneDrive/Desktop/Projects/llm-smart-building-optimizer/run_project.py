#!/usr/bin/env python3
"""
One-command setup and run for Smart Building Optimizer
"""
import subprocess
import sys
import time
import os
import webbrowser

def run_command(cmd, description, wait=True):
    print(f"\n📌 {description}...")
    try:
        if wait:
            subprocess.run(cmd, shell=True, check=True)
        else:
            subprocess.Popen(cmd, shell=True)
        return True
    except Exception as e:
        print(f"   ⚠️  {e}")
        return False

def main():
    print("=" * 60)
    print("   🏢 SMART BUILDING ENERGY OPTIMIZER - AUTO SETUP")
    print("=" * 60)
    
    # Step 1: Check Ollama
    print("\n1️⃣  Checking Ollama...")
    try:
        result = subprocess.run("ollama --version", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✅ Ollama found: {result.stdout.strip()}")
        else:
            print("   ❌ Ollama not found. Please install from https://ollama.ai")
            return
    except:
        print("   ❌ Ollama not found. Please install from https://ollama.ai")
        return
    
    # Step 2: Start Ollama service
    print("\n2️⃣  Starting Ollama service...")
    try:
        # Kill any existing ollama processes
        subprocess.run("taskkill /f /im ollama.exe 2>nul", shell=True)
        time.sleep(2)
        
        # Start Ollama in background
        ollama_process = subprocess.Popen("ollama serve", shell=True, 
                                         stdout=subprocess.PIPE, 
                                         stderr=subprocess.PIPE)
        time.sleep(5)
        print("   ✅ Ollama service started")
    except Exception as e:
        print(f"   ⚠️  Could not start Ollama: {e}")
    
    # Step 3: Pull model if needed
    print("\n3️⃣  Checking for Llama2 model...")
    try:
        result = subprocess.run("ollama list", shell=True, capture_output=True, text=True)
        if "llama2" not in result.stdout:
            print("   📥 Pulling llama2 model (this may take a few minutes)...")
            subprocess.run("ollama pull llama2", shell=True)
        else:
            print("   ✅ Llama2 model already exists")
    except Exception as e:
        print(f"   ⚠️  Error checking models: {e}")
    
    # Step 4: Setup virtual environment
    print("\n4️⃣  Setting up Python environment...")
    venv_path = os.path.join(os.getcwd(), "venv")
    
    if not os.path.exists(venv_path):
        print("   🐍 Creating virtual environment...")
        run_command("python -m venv venv", "Creating venv")
    else:
        print("   ✅ Virtual environment already exists")
    
    # Step 5: Install requirements
    print("\n5️⃣  Installing Python packages...")
    
    # Create requirements.txt if it doesn't exist
    if not os.path.exists("requirements.txt"):
        with open("requirements.txt", "w") as f:
            f.write("""langchain==0.1.0
langchain-community==0.0.10
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pandas==2.1.3
numpy==1.24.3
scikit-learn==1.3.2
matplotlib==3.8.2
pyyaml==6.0.1
requests==2.31.0
ollama==0.1.7
faker==20.1.0""")
    
    # Install packages
    if os.name == 'nt':  # Windows
        pip_cmd = ".\\venv\\Scripts\\pip install -r requirements.txt"
        python_cmd = ".\\venv\\Scripts\\python"
    else:  # Linux/Mac
        pip_cmd = "./venv/bin/pip install -r requirements.txt"
        python_cmd = "./venv/bin/python"
    
    run_command(pip_cmd, "Installing dependencies")
    
    # Step 6: Start the API server
    print("\n6️⃣  Starting Smart Building Optimizer API...")
    print("   🌐 API will be available at: http://localhost:8000")
    print("   📚 API Documentation: http://localhost:8000/docs")
    print("   🚨 Press Ctrl+C to stop the server")
    
    # Open browser to docs
    time.sleep(2)
    webbrowser.open("http://localhost:8000/docs")
    
    # Run the FastAPI server
    if os.name == 'nt':  # Windows
        uvicorn_cmd = f"{python_cmd} -m uvicorn src.api.fastapi_app:app --host 0.0.0.0 --port 8000 --reload"
    else:
        uvicorn_cmd = f"{python_cmd} -m uvicorn src.api.fastapi_app:app --host 0.0.0.0 --port 8000 --reload"
    
    try:
        subprocess.run(uvicorn_cmd, shell=True)
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
    
    # Cleanup
    print("\n🧹 Cleaning up...")
    try:
        ollama_process.terminate()
    except:
        pass

if __name__ == "__main__":
    main()