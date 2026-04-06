"""
Session 5 - S4: Stress Tests 12GB RAM
Suite de pruebas de estrés para validar operación en 12GB RAM

Valida:
- Uso de memoria bajo carga
- Múltiples agentes LLM concurrentes
- Integración completa del sistema
- Límites de RAM (target < 8GB uso)
"""

import time
import psutil
import gc
import threading
from typing import Dict, Any, List
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed

from IMV.core.cognitive_state import get_cognitive_manager, CognitiveState
from IMV.core.llm_service import LLMService, ModelSize
from IMV.core.agents.seat_health_agent import create_seat_health_agent
from IMV.core.crypto_seats import CryptoSeatsRegistry


@dataclass
class StressTestResult:
    """Resultado de prueba de estrés."""
    test_name: str
    passed: bool
    ram_peak_mb: float
    ram_final_mb: float
    duration_ms: float
    iterations: int
    errors: List[str]


class RAMStressTestSuite:
    """Suite de pruebas de estrés para 12GB RAM."""
    
    def __init__(self, max_ram_target_gb: float = 8.0):
        self.max_ram_target_gb = max_ram_target_gb
        self.results: List[StressTestResult] = []
        
    def _get_ram_usage(self) -> float:
        """Obtener uso actual de RAM en MB."""
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    
    def _get_system_ram(self) -> Dict[str, float]:
        """Obtener info de RAM del sistema."""
        mem = psutil.virtual_memory()
        return {
            "total_gb": mem.total / 1024 / 1024 / 1024,
            "available_gb": mem.available / 1024 / 1024 / 1024,
            "used_gb": mem.used / 1024 / 1024 / 1024,
            "percent": mem.percent
        }
    
    def test_cognitive_state_memory(self, iterations: int = 100) -> StressTestResult:
        """Prueba de memoria con CognitiveStateManager."""
        print(f"\n🧪 Test: CognitiveState ({iterations} transiciones)")
        
        start_ram = self._get_ram_usage()
        peak_ram = start_ram
        start_time = time.time()
        errors = []
        
        manager = get_cognitive_manager()
        
        try:
            for i in range(iterations):
                # Transiciones de estado
                manager.transition_to(CognitiveState.OBSERVING, f"test_{i}")
                manager.transition_to(CognitiveState.PROCESSING, f"test_{i}")
                
                # Decisiones
                manager.make_decision(
                    decision_type=manager.__class__.__dict__.get('DecisionType') or __import__('IMV.core.cognitive_state', fromlist=['DecisionType']).DecisionType.ROUTINE,
                    context=f"stress_test_{i}",
                    action=f"action_{i}",
                    confidence=0.8,
                    reasoning=f"Test iteration {i}"
                )
                
                # Verificar memoria
                current_ram = self._get_ram_usage()
                peak_ram = max(peak_ram, current_ram)
                
                # Cada 10 iteraciones, verificar límite
                if i % 10 == 0 and current_ram > self.max_ram_target_gb * 1024:
                    gc.collect()
                    
        except Exception as e:
            errors.append(str(e))
        
        final_ram = self._get_ram_usage()
        duration = (time.time() - start_time) * 1000
        
        # Verificar resultado
        passed = (peak_ram - start_ram) < self.max_ram_target_gb * 1024 * 0.5  # < 50% de target
        
        return StressTestResult(
            test_name="cognitive_state_memory",
            passed=passed,
            ram_peak_mb=peak_ram,
            ram_final_mb=final_ram,
            duration_ms=duration,
            iterations=iterations,
            errors=errors
        )
    
    def test_llm_service_memory(self, iterations: int = 50) -> StressTestResult:
        """Prueba de memoria con LLMService (mock)."""
        print(f"\n🧪 Test: LLMService ({iterations} llamadas)")
        
        start_ram = self._get_ram_usage()
        peak_ram = start_ram
        start_time = time.time()
        errors = []
        
        service = LLMService(ModelSize.LOW_12GB)
        
        try:
            for i in range(iterations):
                response = service.generate(
                    prompt=f"Test stress {i}: ¿Qué es SUITE SOBERANA?",
                    use_cache=True
                )
                
                if not response.success:
                    errors.append(f"Iteration {i}: {response.error}")
                
                current_ram = self._get_ram_usage()
                peak_ram = max(peak_ram, current_ram)
                
                if i % 5 == 0:
                    gc.collect()
                    
        except Exception as e:
            errors.append(str(e))
        
        final_ram = self._get_ram_usage()
        duration = (time.time() - start_time) * 1000
        
        passed = (peak_ram - start_ram) < self.max_ram_target_gb * 1024 * 0.3
        
        return StressTestResult(
            test_name="llm_service_memory",
            passed=passed,
            ram_peak_mb=peak_ram,
            ram_final_mb=final_ram,
            duration_ms=duration,
            iterations=iterations,
            errors=errors
        )
    
    def test_agent_concurrent(self, num_agents: int = 3, cycles: int = 10) -> StressTestResult:
        """Prueba de agentes concurrentes."""
        print(f"\n🧪 Test: {num_agents} Agentes concurrentes ({cycles} ciclos cada uno)")
        
        start_ram = self._get_ram_usage()
        peak_ram = start_ram
        start_time = time.time()
        errors = []
        
        def run_agent(agent_id: int) -> Dict[str, Any]:
            agent = create_seat_health_agent()
            results = []
            
            for i in range(cycles):
                try:
                    action = agent.run_cycle()
                    results.append({"cycle": i, "action": action.action_type if action else None})
                except Exception as e:
                    results.append({"cycle": i, "error": str(e)})
            
            return {"agent_id": agent_id, "results": results}
        
        try:
            with ThreadPoolExecutor(max_workers=num_agents) as executor:
                futures = [executor.submit(run_agent, i) for i in range(num_agents)]
                
                for future in as_completed(futures):
                    try:
                        result = future.result()
                        current_ram = self._get_ram_usage()
                        peak_ram = max(peak_ram, current_ram)
                    except Exception as e:
                        errors.append(str(e))
                        
        except Exception as e:
            errors.append(str(e))
        
        gc.collect()
        final_ram = self._get_ram_usage()
        duration = (time.time() - start_time) * 1000
        
        passed = (peak_ram - start_ram) < self.max_ram_target_gb * 1024 * 0.6
        
        return StressTestResult(
            test_name="agent_concurrent",
            passed=passed,
            ram_peak_mb=peak_ram,
            ram_final_mb=final_ram,
            duration_ms=duration,
            iterations=num_agents * cycles,
            errors=errors
        )
    
    def test_full_system_load(self, duration_seconds: int = 10) -> StressTestResult:
        """Prueba de carga completa del sistema."""
        print(f"\n🧪 Test: Full System Load ({duration_seconds}s)")
        
        start_ram = self._get_ram_usage()
        peak_ram = start_ram
        start_time = time.time()
        errors = []
        iterations = 0
        
        # Componentes
        manager = get_cognitive_manager()
        registry = CryptoSeatsRegistry.get()
        service = LLMService(ModelSize.LOW_12GB)
        agent = create_seat_health_agent()
        
        try:
            while (time.time() - start_time) < duration_seconds:
                # Cognitive state transitions
                manager.transition_to(CognitiveState.PROCESSING, f"load_test_{iterations}")
                
                # CryptoSeats operations
                report = registry.status_report()
                
                # LLM query
                service.generate(f"Test {iterations}", use_cache=True)
                
                # Agent cycle (cada 2 iteraciones)
                if iterations % 2 == 0:
                    agent.run_cycle()
                
                iterations += 1
                
                # Monitor RAM
                current_ram = self._get_ram_usage()
                peak_ram = max(peak_ram, current_ram)
                
                # Si excedemos límite, forzar GC
                if current_ram > self.max_ram_target_gb * 1024:
                    gc.collect()
                    
        except Exception as e:
            errors.append(str(e))
        
        final_ram = self._get_ram_usage()
        duration = (time.time() - start_time) * 1000
        
        passed = (peak_ram - start_ram) < self.max_ram_target_gb * 1024
        
        return StressTestResult(
            test_name="full_system_load",
            passed=passed,
            ram_peak_mb=peak_ram,
            ram_final_mb=final_ram,
            duration_ms=duration,
            iterations=iterations,
            errors=errors
        )
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Ejecutar todas las pruebas de estrés."""
        print("=" * 60)
        print("🧪 SPRINT 5 S4 - STRESS TESTS 12GB RAM")
        print("=" * 60)
        
        # Info del sistema
        sys_ram = self._get_system_ram()
        print(f"\n📊 Sistema:")
        print(f"   RAM Total: {sys_ram['total_gb']:.1f}GB")
        print(f"   RAM Disponible: {sys_ram['available_gb']:.1f}GB")
        print(f"   Target máximo: {self.max_ram_target_gb}GB")
        
        # Ejecutar tests
        self.results = [
            self.test_cognitive_state_memory(100),
            self.test_llm_service_memory(50),
            self.test_agent_concurrent(3, 10),
            self.test_full_system_load(10)
        ]
        
        # Reporte
        return self._generate_report()
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generar reporte de resultados."""
        print("\n" + "=" * 60)
        print("📊 RESULTADOS")
        print("=" * 60)
        
        all_passed = all(r.passed for r in self.results)
        total_iterations = sum(r.iterations for r in self.results)
        peak_ram_overall = max(r.ram_peak_mb for r in self.results)
        
        for result in self.results:
            status = "✅ PASS" if result.passed else "❌ FAIL"
            print(f"\n{status} {result.test_name}")
            print(f"   Iteraciones: {result.iterations}")
            print(f"   RAM Peak: {result.ram_peak_mb:.1f}MB")
            print(f"   RAM Final: {result.ram_final_mb:.1f}MB")
            print(f"   Duración: {result.duration_ms:.0f}ms")
            if result.errors:
                print(f"   Errores: {len(result.errors)}")
        
        print(f"\n{'=' * 60}")
        print(f"📈 RESUMEN")
        print(f"   Tests: {len(self.results)}")
        print(f"   Pasados: {sum(1 for r in self.results if r.passed)}/{len(self.results)}")
        print(f"   Total iteraciones: {total_iterations}")
        print(f"   RAM Peak global: {peak_ram_overall:.1f}MB ({peak_ram_overall/1024:.2f}GB)")
        print(f"   Target: < {self.max_ram_target_gb}GB")
        print(f"   Resultado: {'✅ 12GB COMPLIANT' if all_passed else '❌ EXCEDE LÍMITE'}")
        
        return {
            "all_passed": all_passed,
            "tests_total": len(self.results),
            "tests_passed": sum(1 for r in self.results if r.passed),
            "peak_ram_mb": peak_ram_overall,
            "peak_ram_gb": peak_ram_overall / 1024,
            "target_ram_gb": self.max_ram_target_gb,
            "compliant_12gb": peak_ram_overall < self.max_ram_target_gb * 1024,
            "details": [
                {
                    "name": r.test_name,
                    "passed": r.passed,
                    "ram_peak_mb": r.ram_peak_mb,
                    "iterations": r.iterations
                }
                for r in self.results
            ]
        }


if __name__ == "__main__":
    suite = RAMStressTestSuite(max_ram_target_gb=8.0)
    report = suite.run_all_tests()
    
    print("\n" + "=" * 60)
    print("✅ Stress Tests Completados")
    print(f"12GB RAM Compliance: {report['compliant_12gb']}")
    print("=" * 60)
