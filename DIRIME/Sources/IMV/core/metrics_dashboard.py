"""
Session 4 - Metrics Dashboard
Dashboard de métricas para visualización en tiempo real
"""

import json
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DashboardWidget:
    """Widget individual del dashboard."""
    title: str
    type: str  # 'metric', 'chart', 'list', 'health'
    value: Any
    unit: str = ""
    status: str = "normal"  # normal, warning, critical
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'type': self.type,
            'value': self.value,
            'unit': self.unit,
            'status': self.status
        }


class MetricsDashboard:
    """
    Dashboard de métricas para Session 4.
    Genera visualizaciones en tiempo real del sistema.
    """
    
    def __init__(self):
        self.widgets: List[DashboardWidget] = []
        self.refresh_interval = 5  # segundos
        self.last_update = 0
    
    def generate_dashboard(self) -> Dict[str, Any]:
        """Generar dashboard completo con todas las métricas."""
        self.widgets = []
        
        # Importar monitor
        from IMV.core.realtime_monitor import get_monitor
        monitor = get_monitor()
        
        # Obtener métricas actuales
        metrics = monitor.get_current_metrics()
        health = monitor.get_system_health()
        
        # Widget 1: Foundation Score
        if metrics:
            foundation_score = metrics.get('foundation_score', 0)
            status = 'normal' if foundation_score >= 90 else 'warning' if foundation_score >= 70 else 'critical'
            self.widgets.append(DashboardWidget(
                title="Foundation Score",
                type="metric",
                value=foundation_score,
                unit="/100",
                status=status
            ))
        
        # Widget 2: System Health
        if health:
            health_pct = health.get('health_percentage', 0)
            status = health.get('status', 'unknown')
            self.widgets.append(DashboardWidget(
                title="System Health",
                type="health",
                value=f"{health_pct}%",
                unit=status,
                status=status if status != 'unknown' else 'normal'
            ))
        
        # Widget 3: Memory Usage
        if metrics:
            memory_mb = metrics.get('memory_usage_mb', 0)
            status = 'normal' if memory_mb < 100 else 'warning' if memory_mb < 500 else 'critical'
            self.widgets.append(DashboardWidget(
                title="Memory Usage",
                type="metric",
                value=f"{memory_mb:.1f}",
                unit="MB",
                status=status
            ))
        
        # Widget 4: Social Components
        if metrics:
            social_active = metrics.get('social_components_active', 0)
            status = 'normal' if social_active >= 5 else 'warning' if social_active >= 3 else 'critical'
            self.widgets.append(DashboardWidget(
                title="Social Components",
                type="metric",
                value=social_active,
                unit="/5 active",
                status=status
            ))
        
        # Widget 5: Crypto Seats
        if metrics:
            crypto_active = metrics.get('crypto_seats_active', 0)
            status = 'normal' if crypto_active >= 8 else 'warning' if crypto_active >= 5 else 'critical'
            self.widgets.append(DashboardWidget(
                title="Crypto Seats",
                type="metric",
                value=crypto_active,
                unit="/8 active",
                status=status
            ))
        
        # Widget 6: Agents Status
        if metrics:
            agents_loaded = metrics.get('agents_loaded', 0)
            sessions = metrics.get('agents_active_sessions', 0)
            self.widgets.append(DashboardWidget(
                title="Agents",
                type="list",
                value=f"{agents_loaded} loaded, {sessions} sessions",
                unit="",
                status="normal"
            ))
        
        # Widget 7: API Statistics
        if metrics:
            requests = metrics.get('api_requests_total', 0)
            errors = metrics.get('api_errors_total', 0)
            error_rate = (errors / requests * 100) if requests > 0 else 0
            status = 'normal' if error_rate < 1 else 'warning' if error_rate < 5 else 'critical'
            self.widgets.append(DashboardWidget(
                title="API Stats",
                type="metric",
                value=f"{requests} req, {errors} err",
                unit=f"({error_rate:.1f}%)",
                status=status
            ))
        
        # Widget 8: Uptime
        if metrics:
            uptime = metrics.get('uptime_seconds', 0)
            hours = int(uptime / 3600)
            minutes = int((uptime % 3600) / 60)
            self.widgets.append(DashboardWidget(
                title="Uptime",
                type="metric",
                value=f"{hours}h {minutes}m",
                unit="",
                status="normal"
            ))
        
        self.last_update = time.time()
        
        return {
            'dashboard_timestamp': self.last_update,
            'refresh_interval': self.refresh_interval,
            'widgets_count': len(self.widgets),
            'widgets': [w.to_dict() for w in self.widgets],
            'summary': self._generate_summary()
        }
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generar resumen ejecutivo."""
        critical_count = sum(1 for w in self.widgets if w.status == 'critical')
        warning_count = sum(1 for w in self.widgets if w.status == 'warning')
        normal_count = sum(1 for w in self.widgets if w.status == 'normal')
        
        overall_status = 'healthy'
        if critical_count > 0:
            overall_status = 'critical'
        elif warning_count > 0:
            overall_status = 'warning'
        
        return {
            'overall_status': overall_status,
            'widgets_healthy': normal_count,
            'widgets_warning': warning_count,
            'widgets_critical': critical_count,
            'total_widgets': len(self.widgets),
            'message': self._get_status_message(overall_status)
        }
    
    def _get_status_message(self, status: str) -> str:
        """Obtener mensaje de estado."""
        messages = {
            'healthy': '✅ All systems operational',
            'warning': '⚠️ Some systems need attention',
            'critical': '❌ Critical issues detected'
        }
        return messages.get(status, 'Unknown status')
    
    def render_cli(self) -> str:
        """Renderizar dashboard para CLI (terminal)."""
        dashboard = self.generate_dashboard()
        
        lines = []
        lines.append("=" * 70)
        lines.append("SESSION 4 - METRICS DASHBOARD")
        lines.append("=" * 70)
        lines.append(f"Last Update: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(dashboard['dashboard_timestamp']))}")
        lines.append(f"Refresh Interval: {dashboard['refresh_interval']}s")
        lines.append("")
        
        # Summary
        summary = dashboard['summary']
        lines.append(f"OVERALL STATUS: {summary['overall_status'].upper()}")
        lines.append(f"  ✅ Healthy: {summary['widgets_healthy']}")
        lines.append(f"  ⚠️  Warning: {summary['widgets_warning']}")
        lines.append(f"  ❌ Critical: {summary['widgets_critical']}")
        lines.append(f"  Total Widgets: {summary['total_widgets']}")
        lines.append("")
        lines.append("-" * 70)
        
        # Widgets
        for widget in dashboard['widgets']:
            status_icon = {
                'normal': '✅',
                'warning': '⚠️',
                'critical': '❌'
            }.get(widget['status'], '⚪')
            
            value_str = f"{widget['value']} {widget['unit']}".strip()
            lines.append(f"{status_icon} {widget['title']:<25} | {value_str}")
        
        lines.append("-" * 70)
        lines.append(summary['message'])
        lines.append("=" * 70)
        
        return "\n".join(lines)
    
    def render_json(self) -> str:
        """Renderizar dashboard como JSON."""
        dashboard = self.generate_dashboard()
        return json.dumps(dashboard, indent=2)
    
    def render_html(self) -> str:
        """Renderizar dashboard como HTML simple."""
        dashboard = self.generate_dashboard()
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Session 4 - Metrics Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .header {{ background: #333; color: white; padding: 20px; border-radius: 5px; }}
        .summary {{ background: white; padding: 15px; margin: 10px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .widget {{ background: white; padding: 15px; margin: 10px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .status-normal {{ border-left: 5px solid #4CAF50; }}
        .status-warning {{ border-left: 5px solid #FF9800; }}
        .status-critical {{ border-left: 5px solid #F44336; }}
        .timestamp {{ color: #666; font-size: 0.9em; }}
        h1 {{ margin: 0; }}
        h2 {{ color: #333; border-bottom: 2px solid #ddd; padding-bottom: 10px; }}
        .metric {{ font-size: 1.5em; font-weight: bold; color: #333; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🏛️ SUITE SOBERANA - Session 4 Dashboard</h1>
        <p class="timestamp">Last Update: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(dashboard['dashboard_timestamp']))}</p>
    </div>
    
    <div class="summary">
        <h2>System Summary</h2>
        <p><strong>Status:</strong> {dashboard['summary']['overall_status'].upper()}</p>
        <p>✅ Healthy: {dashboard['summary']['widgets_healthy']} | 
           ⚠️ Warning: {dashboard['summary']['widgets_warning']} | 
           ❌ Critical: {dashboard['summary']['widgets_critical']}</p>
        <p>{dashboard['summary']['message']}</p>
    </div>
"""
        
        for widget in dashboard['widgets']:
            status_class = f"status-{widget['status']}"
            html += f"""
    <div class="widget {status_class}">
        <h3>{widget['title']}</h3>
        <p class="metric">{widget['value']} {widget['unit']}</p>
        <p>Status: {widget['status'].upper()}</p>
    </div>
"""
        
        html += """
</body>
</html>
"""
        return html
    
    def save_dashboard(self, output_path: Path, format: str = 'html'):
        """Guardar dashboard en archivo."""
        if format == 'html':
            content = self.render_html()
            suffix = '.html'
        elif format == 'json':
            content = self.render_json()
            suffix = '.json'
        else:
            content = self.render_cli()
            suffix = '.txt'
        
        output_file = output_path / f"dashboard_{int(time.time())}{suffix}"
        output_file.write_text(content)
        return output_file


# Singleton
dashboard_instance = None

def get_dashboard() -> MetricsDashboard:
    """Obtener instancia singleton del dashboard."""
    global dashboard_instance
    if dashboard_instance is None:
        dashboard_instance = MetricsDashboard()
    return dashboard_instance


if __name__ == "__main__":
    # Demo
    print("=== Session 4 - Metrics Dashboard Demo ===\n")
    
    dashboard = get_dashboard()
    
    # Render CLI version
    cli_output = dashboard.render_cli()
    print(cli_output)
    
    print("\n✅ Dashboard demo complete")
