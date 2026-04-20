from langchain_community.llms import Ollama
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

class OllamaLLM:
    """Wrapper for Ollama LLM integration"""
    
    def __init__(self, model_name: str = "llama2", base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama LLM
        
        Args:
            model_name: Ollama model name (llama2, mistral, codellama, etc.)
            base_url: Ollama server URL
        """
        self.model_name = model_name
        self.base_url = base_url
        self.llm = self._initialize_llm()
        
    def _initialize_llm(self):
        """Initialize the Ollama LLM"""
        try:
            llm = Ollama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=0.1,
                callbacks=[StreamingStdOutCallbackHandler()],
                num_predict=512,  # Max tokens to generate
                top_k=40,
                top_p=0.9,
                repeat_penalty=1.1
            )
            
            # Test connection
            response = llm.invoke("Test")
            logger.info(f"Ollama initialized with model: {self.model_name}")
            logger.info(f"Connection test response: {response[:50]}...")
            
            return llm
            
        except Exception as e:
            logger.error(f"Failed to initialize Ollama: {e}")
            logger.info("Make sure Ollama is running: 'ollama serve'")
            raise
    
    @classmethod
    def get_available_models(cls, base_url: str = "http://localhost:11434") -> List[str]:
        """Get list of available Ollama models"""
        import requests
        try:
            response = requests.get(f"{base_url}/api/tags")
            if response.status_code == 200:
                models = [model['name'] for model in response.json().get('models', [])]
                return models
        except Exception as e:
            logger.error(f"Failed to fetch models: {e}")
        return []
    
    def switch_model(self, new_model: str):
        """Switch to a different Ollama model"""
        self.model_name = new_model
        self.llm = Ollama(
            model=new_model,
            base_url=self.base_url,
            temperature=0.1
        )
        logger.info(f"Switched to model: {new_model}")