import requests
import time
from typing import Dict, Any, Tuple
from ..config import OLLAMA_URL, LLM_MODEL

class LocalLLMClient:
    def __init__(self, default_model: str = None):
        self.default_model = default_model or LLM_MODEL

    def is_available(self) -> Tuple[bool, str]:
        """
        Checks if Ollama service is reachable. Returns (available_bool, message).
        """
        try:
            res = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
            if res.status_code == 200:
                models = [m.get("name") for m in res.json().get("models", [])]
                return True, f"Ollama online. Available models: {', '.join(models) if models else 'None'}"
            return False, f"Ollama returned HTTP status code {res.status_code}"
        except Exception as e:
            return False, f"Ollama connection error: {str(e)}"

    def generate(self, prompt: str, system_prompt: str = "", model: str = None, temperature: float = 0.2) -> Tuple[str, float]:
        """
        Generates text given a prompt using the local Ollama LLM.
        Returns (generated_answer, generation_latency_seconds).
        """
        model_name = model or self.default_model
        start_time = time.time()

        payload = {
            "model": model_name,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "top_p": 0.9,
                "num_predict": 512
            }
        }

        try:
            response = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=120)
            latency = time.time() - start_time

            if response.status_code == 200:
                answer = response.json().get("response", "").strip()
                return answer, round(latency, 3)
            else:
                error_msg = f"[Ollama Error {response.status_code}]: Could not generate response using model '{model_name}'."
                return error_msg, round(latency, 3)
        except Exception as e:
            latency = time.time() - start_time
            # Graceful fallback explanation if Ollama server is offline or downloading
            fallback_answer = (
                f"[Local Inference Fallback]: Unable to connect to Ollama at {OLLAMA_URL}. "
                f"Please ensure Ollama service is running (`ollama serve`) and model '{model_name}' is pulled (`ollama pull {model_name}`). "
                f"Details: {str(e)}"
            )
            return fallback_answer, round(latency, 3)
