"""
Session 5 - S3: SeatHealthAgent
Agente autónomo para monitoreo de salud de asientos criptográficos

Extiende LLMAgent para operar sobre CryptoSeats, detectando anomalías,
sugiriendo optimizaciones y ejecutando acciones correctivas.
"""

import time
import gc
from typing import Dict, Any, List, Optional

from IMV.core.llm_agent import LLMAgent, AgentObservation, AgentAction
from IMV.core.llm_service import LLMService, ModelSize
from IMV.core.crypto_seats import CryptoSeatsRegistry, SeatStatus


class SeatHealthAgent(LLMAgent):
    """
    Agente de monitoreo de salud de asientos criptográficos.
    
    Responsabilidades:
    - Monitorear estado de todos los CryptoSeats
    - Detectar degradación de rendimiento
    - Sugerir/executar acciones correctivas
    - Reportar anomalías al sistema
    """
    
    def __init__(
        self,
        llm_service: Optional[LLMService] = None,
        registry: Optional[CryptoSeatsRegistry] = None
    ):
        super().__init__(
            agent_id="seat_health_agent",
            llm_service=llm_service or LLMService(ModelSize.LOW_12GB)
        )
        
        self.registry = registry or CryptoSeatsRegistry.get()
        self.thresholds = {
            "memory_usage_max": 100 * 1024 * 1024,  # 100MB
            "threat_level_max": 50,  # 0-100
            "inactive_timeout": 3600,  # 1 hora
        }
        
        # Acciones específicas de este agente
        self._actions_catalog = [
            {
                "name": "restart_seat",
                "type": "maintenance",
                "target": "crypto_seat",
                "params": {"action": "restart"},
                "description": "Reiniciar asiento para liberar memoria"
            },
            {
                "name": "isolate_seat",
                "type": "security",
                "target": "crypto_seat",
                "params": {"action": "isolate"},
                "description": "Aislar asiento comprometido"
            },
            {
                "name": "optimize_memory",
                "type": "optimization",
                "target": "crypto_seat",
                "params": {"action": "gc"},
                "description": "Forzar garbage collection en asiento"
            },
            {
                "name": "alert_admin",
                "type": "notification",
                "target": "system",
                "params": {"severity": "warning"},
                "description": "Generar alerta para administrador"
            },
            {
                "name": "increase_threat_monitoring",
                "type": "security",
                "target": "shield_seat",
                "params": {"action": "increase_defense"},
                "description": "Aumentar nivel de monitoreo de amenazas"
            },
            {
                "name": "no_action",
                "type": "monitoring",
                "target": "none",
                "params": {},
                "description": "Continuar monitoreo sin acción"
            }
        ]
    
    def perceive(self) -> AgentObservation:
        """
        Observar estado de todos los asientos criptográficos.
        
        Returns:
            AgentObservation con datos de salud de asientos
        """
        report = self.registry.status_report()
        
        sensor_data = {
            "total_seats": report["total_seats"],
            "active_seats": report["active_seats"],
            "compromised_seats": report["compromised_seats"],
            "seats_detail": {}
        }
        
        # Analizar cada asiento
        issues_detected = []
        for seat_id, seat_report in report["seats"].items():
            seat_info = {
                "status": seat_report["status"],
                "integrity": seat_report.get("integrity", 0),
                "last_activity": seat_report.get("last_activity", 0),
            }
            
            # Datos específicos por tipo de asiento
            if "threat_level" in seat_report:
                seat_info["threat_level"] = seat_report["threat_level"]
                if seat_report["threat_level"] > self.thresholds["threat_level_max"]:
                    issues_detected.append(f"{seat_id}: threat_level={seat_report['threat_level']}")
            
            if "memory_usage" in seat_report:
                seat_info["memory_usage"] = seat_report["memory_usage"]
                if seat_report["memory_usage"] > self.thresholds["memory_usage_max"]:
                    issues_detected.append(f"{seat_id}: high_memory={seat_report['memory_usage']}")
            
            # Detectar inactividad
            time_inactive = time.time() - seat_report.get("last_activity", 0)
            if time_inactive > self.thresholds["inactive_timeout"]:
                issues_detected.append(f"{seat_id}: inactive={time_inactive:.0f}s")
            
            sensor_data["seats_detail"][seat_id] = seat_info
        
        # Calcular prioridad
        priority = 5
        if report["compromised_seats"] > 0:
            priority = 10
        elif len(issues_detected) > 2:
            priority = 8
        elif len(issues_detected) > 0:
            priority = 6
        
        context = f"""Estado del registro de asientos:
- Activos: {report['active_seats']}/{report['total_seats']}
- Comprometidos: {report['compromised_seats']}
- Problemas detectados: {len(issues_detected)}
{chr(10).join(f"  - {issue}" for issue in issues_detected[:5])}
"""
        
        return AgentObservation(
            timestamp=time.time(),
            sensor_data=sensor_data,
            context=context,
            priority=priority
        )
    
    def act(self, action: AgentAction) -> Dict[str, Any]:
        """
        Ejecutar acción sobre asientos criptográficos.
        
        Args:
            action: Acción decidida por el LLM
            
        Returns:
            Resultado de la ejecución
        """
        action_name = action.parameters.get("action", "noop")
        target_seat = action.target
        
        try:
            if action_name == "restart_seat":
                # Simular reinicio (en implementación real sería más complejo)
                gc.collect()
                return {
                    "success": True,
                    "action": "restart_seat",
                    "message": f"Seat {target_seat} memory optimized",
                    "memory_freed_mb": 50  # Estimación
                }
            
            elif action_name == "isolate_seat":
                seat = self.registry.get_seat(target_seat)
                if seat:
                    seat.status = SeatStatus.COMPROMISED
                    return {
                        "success": True,
                        "action": "isolate_seat",
                        "message": f"Seat {target_seat} isolated"
                    }
                return {"success": False, "error": "Seat not found"}
            
            elif action_name == "optimize_memory":
                gc.collect()
                return {
                    "success": True,
                    "action": "optimize_memory",
                    "message": "Memory optimized across all seats"
                }
            
            elif action_name == "alert_admin":
                return {
                    "success": True,
                    "action": "alert_admin",
                    "message": f"Alert generated: {action.llm_reasoning[:100]}",
                    "severity": action.parameters.get("severity", "warning")
                }
            
            elif action_name == "increase_threat_monitoring":
                shield_seat = self.registry.get_seat("shield_seat")
                if shield_seat and hasattr(shield_seat, 'activate_defense'):
                    shield_seat.activate_defense("pattern_detection")
                    return {
                        "success": True,
                        "action": "increase_threat_monitoring",
                        "message": "ShieldSeat defenses activated"
                    }
                return {"success": False, "error": "ShieldSeat not available"}
            
            elif action_name == "no_action":
                return {
                    "success": True,
                    "action": "no_action",
                    "message": "Continued monitoring"
                }
            
            else:
                return {"success": False, "error": f"Unknown action: {action_name}"}
                
        except Exception as e:
            return {
                "success": False,
                "action": action_name,
                "error": str(e)
            }
    
    def _get_available_actions(self) -> List[Dict[str, Any]]:
        """Retornar acciones disponibles según estado actual."""
        # Filtrar acciones basado en estado del sistema
        report = self.registry.status_report()
        
        available = self._actions_catalog.copy()
        
        # Si no hay asientos comprometidos, quitar isolate_seat
        if report["compromised_seats"] == 0:
            available = [a for a in available if a["name"] != "isolate_seat"]
        
        # Si threat level es bajo, quitar increase_threat_monitoring
        shield_seat = self.registry.get_seat("shield_seat")
        if shield_seat and hasattr(shield_seat, 'threat_level'):
            if shield_seat.threat_level < 30:
                available = [a for a in available if a["name"] != "increase_threat_monitoring"]
        
        return available
    
    def get_health_report(self) -> Dict[str, Any]:
        """Generar reporte de salud completo."""
        agent_status = self.get_status_report()
        registry_report = self.registry.status_report()
        
        return {
            "agent": agent_status,
            "seats": registry_report,
            "recommendations": self._generate_recommendations(),
            "timestamp": time.time()
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generar recomendaciones basadas en estado."""
        recommendations = []
        report = self.registry.status_report()
        
        if report["compromised_seats"] > 0:
            recommendations.append(f"⚠️ {report['compromised_seats']} asiento(s) comprometido(s) - revisión inmediata")
        
        shield = self.registry.get_seat("shield_seat")
        if shield and hasattr(shield, 'threat_level') and shield.threat_level > 50:
            recommendations.append(f"🛡️ Nivel de amenaza alto ({shield.threat_level}) - activar defensas")
        
        inactive_ratio = (report["total_seats"] - report["active_seats"]) / report["total_seats"]
        if inactive_ratio > 0.3:
            recommendations.append(f"📊 {inactive_ratio:.0%} asientos inactivos - revisar configuración")
        
        return recommendations


# Factory function
def create_seat_health_agent(
    llm_service: Optional[LLMService] = None,
    registry: Optional[CryptoSeatsRegistry] = None
) -> SeatHealthAgent:
    """Crear instancia de SeatHealthAgent."""
    return SeatHealthAgent(llm_service, registry)


if __name__ == "__main__":
    print("🛡️ SeatHealthAgent - SUITE SOBERANA")
    print("=" * 50)
    
    # Crear agente
    agent = create_seat_health_agent()
    
    print("\n📊 Estado inicial:")
    report = agent.get_health_report()
    print(f"  Asientos: {report['seats']['total_seats']}")
    print(f"  Activos: {report['seats']['active_seats']}")
    print(f"  Comprometidos: {report['seats']['compromised_seats']}")
    
    print("\n🔄 Ejecutando ciclo de monitoreo...")
    action = agent.run_cycle()
    
    if action:
        print(f"\n✅ Acción ejecutada:")
        print(f"  Tipo: {action.action_type}")
        print(f"  Target: {action.target}")
        print(f"  Confianza: {action.confidence:.2f}")
        print(f"  Reasoning: {action.llm_reasoning[:100]}...")
    else:
        print("\n❌ Error en ciclo de agente")
    
    print("\n📈 Reporte final:")
    final_report = agent.get_health_report()
    print(f"  Total decisiones: {final_report['agent']['total_decisions']}")
    print(f"  Tasa de éxito: {final_report['agent']['success_rate']:.1%}")
    
    if final_report['recommendations']:
        print(f"\n⚠️ Recomendaciones:")
        for rec in final_report['recommendations']:
            print(f"  - {rec}")
    
    print("\n✅ SeatHealthAgent funcional")
