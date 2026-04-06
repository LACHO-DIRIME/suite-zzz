"""
LLM Hardware Configuration Profiles
Configuración de modelos según capacidad de hardware

Perfiles soportados:
- 12GB RAM (PC actual): Llama 3.1 8B Q4, Mistral 7B Q4
- 32GB RAM (PC futura): Mixtral 8x7B Q4, Llama 3.1 70B Q4 (opcional)
"""

from dataclasses import dataclass
from typing import List, Dict, Any
from enum import Enum


class HardwareProfile(Enum):
    """Perfiles de hardware soportados."""
    PC_12GB = "pc_12gb"      # PC actual
    PC_32GB = "pc_32gb"      # PC futura


@dataclass
class ModelProfile:
    """Perfil de modelo LLM."""
    name: str
    size_gb: float
    quant: str
    context: int
    ram_required_gb: float
    primary_use: str


# Configuraciones por perfil de hardware
HARDWARE_PROFILES = {
    HardwareProfile.PC_12GB: {
        "max_ram_gb": 12,
        "available_ram_for_llm_gb": 6,  # Dejar margen para sistema
        "models": [
            ModelProfile(
                name="llama3.1:8b",
                size_gb=4.7,
                quant="Q4_K_M",
                context=8192,
                ram_required_gb=5.5,
                primary_use="general_nlp"
            ),
            ModelProfile(
                name="mistral:7b",
                size_gb=4.1,
                quant="Q4_K_M",
                context=8192,
                ram_required_gb=5.0,
                primary_use="fallback"
            ),
            ModelProfile(
                name="phi3:medium",
                size_gb=3.8,
                quant="Q4",
                context=4096,
                ram_required_gb=4.5,
                primary_use="code_reasoning"
            ),
        ],
        "cloud_fallback": "groq",
        "recommended_primary": "llama3.1:8b",
        "recommended_fallback": "mistral:7b"
    },
    
    HardwareProfile.PC_32GB: {
        "max_ram_gb": 32,
        "available_ram_for_llm_gb": 28,
        "models": [
            ModelProfile(
                name="mixtral:8x7b",
                size_gb=26.0,
                quant="Q4_K_M",
                context=32768,
                ram_required_gb=29.0,
                primary_use="advanced_reasoning"
            ),
            ModelProfile(
                name="gemma2:27b",
                size_gb=17.0,
                quant="Q4",
                context=8192,
                ram_required_gb=20.0,
                primary_use="general_nlp"
            ),
            ModelProfile(
                name="llama3.1:8b",
                size_gb=4.7,
                quant="F16",
                context=8192,
                ram_required_gb=9.0,
                primary_use="fast_inference"
            ),
        ],
        "cloud_fallback": "groq",
        "recommended_primary": "mixtral:8x7b",
        "recommended_fast": "llama3.1:8b-f16"
    }
}


def get_profile(hw_profile: HardwareProfile) -> Dict[str, Any]:
    """Obtener configuración para perfil de hardware."""
    return HARDWARE_PROFILES[hw_profile]


def list_available_models(hw_profile: HardwareProfile) -> List[str]:
    """Listar modelos disponibles para perfil."""
    profile = get_profile(hw_profile)
    return [m.name for m in profile["models"]]


def get_model_info(hw_profile: HardwareProfile, model_name: str) -> ModelProfile:
    """Obtener info de modelo específico."""
    profile = get_profile(hw_profile)
    for model in profile["models"]:
        if model.name == model_name:
            return model
    raise ValueError(f"Modelo {model_name} no encontrado para {hw_profile.value}")


# Comandos Ollama para cada modelo
OLLAMA_COMMANDS = {
    "llama3.1:8b": "ollama pull llama3.1:8b",
    "mistral:7b": "ollama pull mistral:7b",
    "phi3:medium": "ollama pull phi3:medium",
    "mixtral:8x7b": "ollama pull mixtral:8x7b",
    "gemma2:27b": "ollama pull gemma2:27b",
}


if __name__ == "__main__":
    print("🖥️ Hardware Profiles - SUITE SOBERANA LLM")
    print("=" * 50)
    
    for profile in HardwareProfile:
        config = get_profile(profile)
        print(f"\n📌 {profile.value.upper()}")
        print(f"   RAM Máxima: {config['max_ram_gb']}GB")
        print(f"   RAM Disponible LLM: {config['available_ram_for_llm_gb']}GB")
        print(f"   Modelos soportados:")
        
        for model in config["models"]:
            status = "✅" if model.ram_required_gb <= config["available_ram_for_llm_gb"] else "⚠️"
            print(f"     {status} {model.name} ({model.size_gb}GB {model.quant}) - {model.primary_use}")
        
        print(f"   Primario recomendado: {config['recommended_primary']}")
        print(f"   Fallback: {config.get('recommended_fallback', config.get('recommended_fast'))}")
    
    print("\n" + "=" * 50)
    print("\nComandos para instalar modelos:")
    for model, cmd in OLLAMA_COMMANDS.items():
        print(f"  {cmd}")
