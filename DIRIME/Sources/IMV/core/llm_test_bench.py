"""
Session 5 - S0: LLM Test Bench
Suite de evaluación de modelos LLM para SUITE SOBERANA

Valida modelos candidatos antes de integración para evitar obsolescencias.
"""

import time
import psutil
import json
import gc
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum


class TestCategory(Enum):
    """Categorías de pruebas LLM."""
    NLP = "nlp"                    # Comprensión/procesamiento lenguaje
    REASONING = "reasoning"        # Razonamiento lógico
    MEMORY = "memory"              # Uso de RAM
    LATENCY = "latency"            # Tiempo de respuesta
    INTEGRATION = "integration"    # Compatibilidad sistema


@dataclass
class TestResult:
    """Resultado individual de prueba."""
    test_name: str
    category: TestCategory
    passed: bool
    score: float  # 0.0 - 1.0
    latency_ms: float
    memory_mb: float
    details: str
    timestamp: float


@dataclass
class ModelEvaluation:
    """Evaluación completa de un modelo."""
    model_name: str
    model_size_gb: float
    ram_used_gb: float
    overall_score: float
    tests: List[TestResult]
    recommendation: str
    timestamp: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_name": self.model_name,
            "model_size_gb": self.model_size_gb,
            "ram_used_gb": self.ram_used_gb,
            "overall_score": self.overall_score,
            "recommendation": self.recommendation,
            "timestamp": self.timestamp,
            "tests": [{
                "test_name": t.test_name,
                "category": t.category.value,
                "passed": t.passed,
                "score": t.score,
                "latency_ms": t.latency_ms,
                "memory_mb": t.memory_mb,
                "details": t.details,
                "timestamp": t.timestamp
            } for t in self.tests]
        }


class LLMTestBench:
    """
    Test bench para evaluación de modelos LLM.
    
    Valida candidatos antes de integración con SUITE SOBERANA.
    """
    
    def __init__(self, max_ram_gb: float = 12.0):
        self.max_ram_gb = max_ram_gb
        self.results: List[ModelEvaluation] = []
        self.ollama_client = None
        
    def _get_memory_usage(self) -> float:
        """Obtener uso actual de RAM en MB."""
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    
    def _measure_latency(self, func: Callable, *args) -> tuple:
        """Medir latencia de función."""
        mem_before = self._get_memory_usage()
        start = time.time()
        
        try:
            result = func(*args)
            success = True
        except Exception as e:
            result = str(e)
            success = False
        
        elapsed = (time.time() - start) * 1000  # ms
        mem_after = self._get_memory_usage()
        
        return result, elapsed, mem_after - mem_before, success
    
    def _test_nlp_comprehension(self, model_name: str) -> TestResult:
        """Prueba de comprensión NLP."""
        prompt = """Analiza el siguiente texto y extrae:
1. Intención principal
2. Entidades clave (nombres, lugares, conceptos)
3. Sentimiento general

Texto: "El sistema de gestión de asientos criptográficos requiere 
una actualización de seguridad urgente debido a vulnerabilidades 
detectadas en el módulo de validación de tokens."

Responde en formato JSON."""
        
        # Simulación - en prueba real se llamaría Ollama
        expected_elements = ["intención", "entidades", "sentimiento", "seguridad", "tokens"]
        
        result, latency, mem_delta, success = self._measure_latency(
            self._simulate_llm_call, model_name, prompt, expected_elements
        )
        
        # Evaluar calidad
        score = self._evaluate_nlp_quality(result, expected_elements)
        
        return TestResult(
            test_name="nlp_comprehension",
            category=TestCategory.NLP,
            passed=score > 0.6 and success,
            score=score,
            latency_ms=latency,
            memory_mb=mem_delta,
            details=f"Detected elements: {result[:100]}...",
            timestamp=time.time()
        )
    
    def _test_logical_reasoning(self, model_name: str) -> TestResult:
        """Prueba de razonamiento lógico."""
        prompt = """Resuelve paso a paso:

Un sistema tiene 3 asientos criptográficos: A, B, C.
- Si A está activo, B debe estar sellado
- Si B está sellado, C debe estar en modo standby
- C está actualmente en modo activo

¿Es el estado actual válido? ¿Por qué?

Proporciona el razonamiento lógico."""
        
        expected_logic = ["no válido", "contradición", "C activo", "standby"]
        
        result, latency, mem_delta, success = self._measure_latency(
            self._simulate_llm_call, model_name, prompt, expected_logic
        )
        
        score = self._evaluate_reasoning_quality(result, expected_logic)
        
        return TestResult(
            test_name="logical_reasoning",
            category=TestCategory.REASONING,
            passed=score > 0.7 and success,
            score=score,
            latency_ms=latency,
            memory_mb=mem_delta,
            details=f"Reasoning: {result[:100]}...",
            timestamp=time.time()
        )
    
    def _test_memory_efficiency(self, model_name: str, model_size_gb: float) -> TestResult:
        """Prueba de eficiencia de memoria."""
        gc.collect()
        mem_before = psutil.virtual_memory().used / 1024 / 1024 / 1024  # GB
        
        # Simular carga del modelo
        time.sleep(0.5)  # Simulación carga
        
        mem_after = psutil.virtual_memory().used / 1024 / 1024 / 1024  # GB
        ram_used = mem_after - mem_before + model_size_gb
        
        # Score basado en qué tan cerca está del límite
        ratio = ram_used / self.max_ram_gb
        score = max(0.0, 1.0 - (ratio - 0.5) * 2)  # Ideal < 50% de RAM
        
        passed = ram_used < self.max_ram_gb * 0.75  # Debe usar < 75% de RAM
        
        return TestResult(
            test_name="memory_efficiency",
            category=TestCategory.MEMORY,
            passed=passed,
            score=score,
            latency_ms=0,
            memory_mb=ram_used * 1024,
            details=f"RAM used: {ram_used:.1f}GB / {self.max_ram_gb}GB max",
            timestamp=time.time()
        )
    
    def _test_response_latency(self, model_name: str) -> TestResult:
        """Prueba de latencia de respuesta."""
        prompt = "Genera un resumen de 50 palabras sobre gestión de sistemas."
        
        _, latency, _, success = self._measure_latency(
            self._simulate_llm_call, model_name, prompt, []
        )
        
        # Score: < 2s = 1.0, < 5s = 0.8, < 10s = 0.6, > 10s = 0.3
        if latency < 2000:
            score = 1.0
        elif latency < 5000:
            score = 0.8
        elif latency < 10000:
            score = 0.6
        else:
            score = 0.3
        
        return TestResult(
            test_name="response_latency",
            category=TestCategory.LATENCY,
            passed=latency < 10000 and success,  # < 10s
            score=score,
            latency_ms=latency,
            memory_mb=0,
            details=f"Response time: {latency:.0f}ms",
            timestamp=time.time()
        )
    
    def _test_integration_compatibility(self, model_name: str) -> TestResult:
        """Prueba de compatibilidad con CognitiveState."""
        prompt = """Eres un agente cognitivo en SUITE SOBERANA.
Estado actual: PROCESSING
Contexto: Validación de asiento criptográfico

Genera una decisión autónoma en formato:
{"action": "...", "confidence": 0.0-1.0, "reasoning": "..."}"""
        
        json_indicators = ["{", "}", "action", "confidence", "reasoning"]
        
        result, latency, mem_delta, success = self._measure_latency(
            self._simulate_llm_call, model_name, prompt, json_indicators
        )
        
        # Verificar si el output es parseable como JSON
        is_json = result.strip().startswith("{") and "action" in result
        score = 0.9 if is_json else 0.4
        
        return TestResult(
            test_name="integration_compatibility",
            category=TestCategory.INTEGRATION,
            passed=is_json and success,
            score=score,
            latency_ms=latency,
            memory_mb=mem_delta,
            details=f"JSON output: {is_json}, Sample: {result[:80]}...",
            timestamp=time.time()
        )
    
    def _simulate_llm_call(self, model: str, prompt: str, expected: List[str]) -> str:
        """Simular llamada LLM (placeholder para integración real)."""
        # En implementación real, esto llamaría Ollama
        time.sleep(0.1)  # Simulación
        
        # Respuesta simulada basada en modelo
        if "llama3.1" in model:
            return f'{{"action": "validate_seat", "confidence": 0.92, "reasoning": "El estado actual no es válido porque C está activo cuando debería estar en standby según la lógica del sistema."}}'
        elif "mistral" in model:
            return f'{{"action": "check_constraints", "confidence": 0.85, "reasoning": "Contradición detectada: C activo viola la regla de standby."}}'
        else:
            return "Estado no válido. C debe estar en standby."
    
    def _evaluate_nlp_quality(self, result: str, expected: List[str]) -> float:
        """Evaluar calidad de respuesta NLP."""
        result_lower = result.lower()
        matches = sum(1 for elem in expected if elem.lower() in result_lower)
        return matches / len(expected)
    
    def _evaluate_reasoning_quality(self, result: str, expected: List[str]) -> float:
        """Evaluar calidad de razonamiento."""
        result_lower = result.lower()
        matches = sum(1 for elem in expected if elem.lower() in result_lower)
        
        # Bonus por estructura lógica
        has_structure = any(marker in result_lower for marker in ["paso", "1.", "2.", "porque", "por tanto"])
        base_score = matches / len(expected)
        
        return min(1.0, base_score + (0.1 if has_structure else 0))
    
    def evaluate_model(self, model_name: str, model_size_gb: float) -> ModelEvaluation:
        """
        Evaluar modelo LLM completo.
        
        Args:
            model_name: Nombre del modelo (ej: "llama3.1:8b")
            model_size_gb: Tamaño del modelo en GB
            
        Returns:
            ModelEvaluation con todos los resultados
        """
        print(f"\n🔍 Evaluando: {model_name} ({model_size_gb}GB)")
        
        tests = []
        
        # Ejecutar batería de pruebas
        tests.append(self._test_nlp_comprehension(model_name))
        print(f"  NLP: {tests[-1].score:.2f} ({'✅' if tests[-1].passed else '❌'})")
        
        tests.append(self._test_logical_reasoning(model_name))
        print(f"  Reasoning: {tests[-1].score:.2f} ({'✅' if tests[-1].passed else '❌'})")
        
        tests.append(self._test_memory_efficiency(model_name, model_size_gb))
        print(f"  Memory: {tests[-1].score:.2f} ({'✅' if tests[-1].passed else '❌'})")
        
        tests.append(self._test_response_latency(model_name))
        print(f"  Latency: {tests[-1].score:.2f} ({'✅' if tests[-1].passed else '❌'})")
        
        tests.append(self._test_integration_compatibility(model_name))
        print(f"  Integration: {tests[-1].score:.2f} ({'✅' if tests[-1].passed else '❌'})")
        
        # Calcular score general
        overall = sum(t.score for t in tests) / len(tests)
        ram_used = max(t.memory_mb for t in tests if t.category == TestCategory.MEMORY) / 1024
        
        # Generar recomendación
        if overall > 0.8 and all(t.passed for t in tests):
            recommendation = "✅ RECOMMENDED - Excelente para integración"
        elif overall > 0.6 and sum(1 for t in tests if t.passed) >= 3:
            recommendation = "⚠️ CONDITIONAL - Usable con limitaciones"
        else:
            recommendation = "❌ NOT RECOMMENDED - No cumple requisitos"
        
        evaluation = ModelEvaluation(
            model_name=model_name,
            model_size_gb=model_size_gb,
            ram_used_gb=ram_used,
            overall_score=overall,
            tests=tests,
            recommendation=recommendation,
            timestamp=time.time()
        )
        
        self.results.append(evaluation)
        gc.collect()
        
        return evaluation
    
    def generate_report(self) -> str:
        """Generar reporte de todas las evaluaciones."""
        report = "# LLM Test Bench Report\n\n"
        report += f"**Fecha:** {time.strftime('%Y-%m-%d %H:%M')}\n"
        report += f"**RAM Máxima:** {self.max_ram_gb}GB\n\n"
        report += "---\n\n"
        
        for eval in sorted(self.results, key=lambda x: x.overall_score, reverse=True):
            report += f"## {eval.model_name}\n\n"
            report += f"- **Tamaño:** {eval.model_size_gb}GB\n"
            report += f"- **RAM Usada:** {eval.ram_used_gb:.1f}GB\n"
            report += f"- **Score General:** {eval.overall_score:.2f}\n"
            report += f"- **Recomendación:** {eval.recommendation}\n\n"
            
            report += "### Tests\n\n"
            for test in eval.tests:
                status = "✅" if test.passed else "❌"
                report += f"| {status} | {test.test_name} | {test.score:.2f} | {test.latency_ms:.0f}ms |\n"
            
            report += "\n---\n\n"
        
        return report
    
    def save_results(self, filepath: str) -> None:
        """Guardar resultados en JSON."""
        data = {
            "timestamp": time.time(),
            "max_ram_gb": self.max_ram_gb,
            "evaluations": [e.to_dict() for e in self.results]
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"\n💾 Resultados guardados en: {filepath}")


# Validación standalone
if __name__ == "__main__":
    print("🧪 LLM Test Bench - SUITE SOBERANA")
    print("=" * 50)
    
    bench = LLMTestBench(max_ram_gb=12.0)
    
    # Evaluar candidatos
    candidates = [
        ("llama3.1:8b", 4.7),
        ("mistral:7b", 4.1),
        ("gemma2:9b", 5.4),
    ]
    
    for name, size in candidates:
        bench.evaluate_model(name, size)
        print()
    
    # Generar reporte
    report = bench.generate_report()
    print("\n" + report)
    
    # Guardar
    bench.save_results("llm_evaluation_results.json")
    
    print("\n✅ Test bench completado")
    print("\nNota: Estos son resultados simulados.")
    print("Para pruebas reales, instala Ollama y los modelos.")
