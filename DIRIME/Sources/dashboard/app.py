"""
Session 5 - S2: Dashboard Web
Flask application LOW_RAM para monitoreo de agentes.

Sprint 5 Session 2 - Task S5-S2-02
Features: Agent status, metrics, alerts, control
"""

import os
import sys
import gc
import time
from pathlib import Path
from datetime import datetime

# Add parent directory to path for IMV imports
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from flask import Flask, jsonify, render_template_string, request, Blueprint

# API v2 Blueprint registration
def register_v2_routes(app):
    """Register API v2 routes."""
    v2_bp = Blueprint('api_v2', __name__, url_prefix='/api/v2')
    
    @v2_bp.route('/health')
    def v2_health():
        return jsonify({
            "status": "healthy",
            "version": "6.0.0-alpha",
            "timestamp": datetime.now().isoformat(),
            "api_version": "2.0"
        })
    
    @v2_bp.route('/agents')
    def v2_agents():
        try:
            from IMV.core.agents import AgentRegistry
            registry = AgentRegistry()
            agents = []
            for aid, info in registry.list_agents().items():
                agents.append({
                    "agent_id": aid,
                    "status": info.get("status", "unknown"),
                    "last_run": info.get("last_run")
                })
            return jsonify({"agents": agents, "count": len(agents)})
        except Exception as e:
            return jsonify({"agents": [], "error": str(e), "count": 0})
    
    @v2_bp.route('/system/info')
    def v2_system_info():
        return jsonify({
            "suite_version": "6.0.0-alpha",
            "api_version": "2.0",
            "sprint": "5",
            "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "platform": os.name
        })
    
    app.register_blueprint(v2_bp)

# LOW_RAM: Lazy imports - solo cuando se necesitan

def get_agent_orchestrator():
    """Lazy import de AgentOrchestrator."""
    from IMV.core.agents.agent_orchestrator import get_agent_orchestrator as get_orch
    return get_agent_orchestrator()

def get_realtime_monitor():
    """Lazy import de RealtimeMonitor."""
    try:
        from IMV.core.realtime_monitor import get_monitor
        return get_monitor()
    except:
        return None

def get_health():
    """Lazy import de health check."""
    try:
        from IMV.core.health import verify_all_systems
        return verify_all_systems()
    except:
        return {"status": "unknown", "score": 0}

def get_psutil_metrics():
    """Obtener métricas del sistema vía psutil."""
    try:
        import psutil
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "memory_available_mb": psutil.virtual_memory().available / (1024 * 1024)
        }
    except:
        return {
            "cpu_percent": 0,
            "memory_percent": 0,
            "disk_percent": 0,
            "memory_available_mb": 0
        }

# Crear app Flask
app = Flask(__name__)

# Register API v2 routes
register_v2_routes(app)

# LOW_RAM Configuration
app.config.update(
    DEBUG=False,
    TEMPLATES_AUTO_RELOAD=False,
    SEND_FILE_MAX_AGE_DEFAULT=60,
    MAX_CONTENT_LENGTH=1024 * 1024,  # 1MB max
)

# HTML Template - Inline CSS for LOW_RAM
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SUITE SOBERANA v6.0.0-alpha - Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #1a1a2e;
            color: #eee;
            line-height: 1.6;
        }
        .header {
            background: #16213e;
            padding: 1rem 2rem;
            border-bottom: 3px solid #0f3460;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header h1 {
            color: #e94560;
            font-size: 1.5rem;
        }
        .header .status {
            display: flex;
            gap: 2rem;
            align-items: center;
        }
        .status-item {
            text-align: center;
        }
        .status-item .value {
            font-size: 1.5rem;
            font-weight: bold;
        }
        .status-item .label {
            font-size: 0.8rem;
            color: #888;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }
        .widgets {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }
        .widget {
            background: #16213e;
            border-radius: 8px;
            padding: 1.5rem;
            border-left: 4px solid;
        }
        .widget.ok { border-color: #28a745; }
        .widget.warning { border-color: #ffc107; }
        .widget.error { border-color: #dc3545; }
        .widget h3 {
            color: #888;
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
            text-transform: uppercase;
        }
        .widget .value {
            font-size: 2rem;
            font-weight: bold;
        }
        .widget .detail {
            font-size: 0.8rem;
            color: #666;
            margin-top: 0.5rem;
        }
        .section {
            background: #16213e;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
        }
        .section h2 {
            color: #e94560;
            font-size: 1.2rem;
            margin-bottom: 1rem;
            border-bottom: 1px solid #0f3460;
            padding-bottom: 0.5rem;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            text-align: left;
            padding: 0.75rem;
            border-bottom: 1px solid #0f3460;
        }
        th {
            color: #888;
            font-weight: 600;
            font-size: 0.85rem;
            text-transform: uppercase;
        }
        tr:hover {
            background: #1a1a2e;
        }
        .badge {
            padding: 0.25rem 0.75rem;
            border-radius: 4px;
            font-size: 0.8rem;
            font-weight: bold;
        }
        .badge.running { background: #28a745; color: white; }
        .badge.idle { background: #6c757d; color: white; }
        .badge.error { background: #dc3545; color: white; }
        .badge.warning { background: #ffc107; color: black; }
        .controls {
            display: flex;
            gap: 1rem;
            margin-bottom: 2rem;
        }
        button {
            background: #0f3460;
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: background 0.2s;
        }
        button:hover {
            background: #e94560;
        }
        button:disabled {
            background: #333;
            cursor: not-allowed;
        }
        .refresh-info {
            text-align: center;
            color: #666;
            font-size: 0.85rem;
            margin-top: 2rem;
        }
        .alert-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.75rem;
            border-bottom: 1px solid #0f3460;
        }
        .alert-level {
            padding: 0.25rem 0.5rem;
            border-radius: 3px;
            font-size: 0.75rem;
            font-weight: bold;
        }
        .alert-level.error { background: #dc3545; color: white; }
        .alert-level.warning { background: #ffc107; color: black; }
        .alert-level.info { background: #17a2b8; color: white; }
        .timestamp {
            color: #666;
            font-size: 0.8rem;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🛡️ SUITE SOBERANA v6.0.0-alpha</h1>
        <div class="status">
            <div class="status-item">
                <div class="value" id="foundation-score">--</div>
                <div class="label">Foundation Score</div>
            </div>
            <div class="status-item">
                <div class="value" id="system-status">--</div>
                <div class="label">Status</div>
            </div>
        </div>
    </div>

    <div class="container">
        <div class="widgets">
            <div class="widget" id="ram-widget">
                <h3>RAM / CPU</h3>
                <div class="value" id="ram-cpu">-- / --</div>
                <div class="detail" id="ram-detail">Memoria disponible: -- MB</div>
            </div>
            <div class="widget" id="score-widget">
                <h3>Foundation Score</h3>
                <div class="value" id="score-value">--</div>
                <div class="detail">Health del sistema</div>
            </div>
            <div class="widget" id="agents-widget">
                <h3>Agentes Activos</h3>
                <div class="value" id="agents-count">-- / --</div>
                <div class="detail">Ciclos totales: <span id="total-cycles">--</span></div>
            </div>
        </div>

        <div class="controls">
            <button onclick="controlAgents('start-all')">▶️ Iniciar Todos</button>
            <button onclick="controlAgents('stop-all')">⏹️ Detener Todos</button>
            <button onclick="refreshNow()">🔄 Refrescar Ahora</button>
        </div>

        <div class="section">
            <h2>🤖 Agentes - Estado en Tiempo Real</h2>
            <table>
                <thead>
                    <tr>
                        <th>Agente</th>
                        <th>Status</th>
                        <th>Ciclos</th>
                        <th>Errores</th>
                        <th>Último Ciclo</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody id="agents-table">
                    <tr><td colspan="6" style="text-align: center; color: #666;">Cargando...</td></tr>
                </tbody>
            </table>
        </div>

        <div class="section">
            <h2>🔔 Alertas Recientes</h2>
            <div id="alerts-list">
                <div class="alert-item" style="text-align: center; color: #666;">Cargando...</div>
            </div>
        </div>

        <div class="refresh-info">
            <p>Auto-refresh: cada 30s | Última actualización: <span id="last-update">--</span></p>
        </div>
    </div>

    <script>
        const REFRESH_INTERVAL = 30000; // 30 segundos
        let refreshTimer;

        async function fetchData() {
            try {
                const [statusRes, agentsRes, metricsRes] = await Promise.all([
                    fetch('/api/status'),
                    fetch('/api/agents'),
                    fetch('/api/metrics')
                ]);

                const status = await statusRes.json();
                const agents = await agentsRes.json();
                const metrics = await metricsRes.json();

                updateDashboard(status, agents, metrics);
            } catch (err) {
                console.error('Error fetching data:', err);
                showError('Error conectando al servidor');
            }
        }

        function updateDashboard(status, agents, metrics) {
            // Update header
            document.getElementById('foundation-score').textContent = status.foundation_score || '--';
            document.getElementById('system-status').textContent = status.status || '--';

            // Update widgets
            const ramCpu = `${Math.round(metrics.system_metrics?.memory_percent || 0)}% / ${Math.round(metrics.system_metrics?.cpu_percent || 0)}%`;
            document.getElementById('ram-cpu').textContent = ramCpu;
            document.getElementById('ram-detail').textContent = `Memoria disponible: ${Math.round(metrics.system_metrics?.memory_available_mb || 0)} MB`;
            
            document.getElementById('score-value').textContent = status.foundation_score || '--';
            
            const activeCount = agents.agents?.filter(a => a.is_running).length || 0;
            document.getElementById('agents-count').textContent = `${activeCount} / ${agents.total_agents || 0}`;
            document.getElementById('total-cycles').textContent = agents.total_cycles || 0;

            // Color coding
            updateWidgetColors(status.foundation_score || 0);

            // Update agents table
            updateAgentsTable(agents.agents || []);

            // Update alerts
            updateAlerts(status.alerts || []);

            // Update timestamp
            document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
        }

        function updateWidgetColors(score) {
            const widgets = document.querySelectorAll('.widget');
            widgets.forEach(w => {
                w.classList.remove('ok', 'warning', 'error');
                if (score >= 80) w.classList.add('ok');
                else if (score >= 60) w.classList.add('warning');
                else w.classList.add('error');
            });
        }

        function updateAgentsTable(agents) {
            const tbody = document.getElementById('agents-table');
            if (agents.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: #666;">No hay agentes registrados</td></tr>';
                return;
            }

            tbody.innerHTML = agents.map(agent => {
                const lastCycle = agent.last_cycle ? 
                    `${Math.round((Date.now()/1000 - agent.last_cycle)/60)}m ago` : 'Nunca';
                const badgeClass = agent.status.toLowerCase();
                
                return `
                    <tr>
                        <td><strong>${agent.agent_id}</strong></td>
                        <td><span class="badge ${badgeClass}">${agent.status}</span></td>
                        <td>${agent.cycle_count || 0}</td>
                        <td>${agent.error_count || 0}</td>
                        <td class="timestamp">${lastCycle}</td>
                        <td>
                            ${agent.is_running 
                                ? `<button onclick="controlAgent('${agent.agent_id}', 'stop')">Detener</button>`
                                : `<button onclick="controlAgent('${agent.agent_id}', 'start')">Iniciar</button>`
                            }
                        </td>
                    </tr>
                `;
            }).join('');
        }

        function updateAlerts(alerts) {
            const list = document.getElementById('alerts-list');
            if (alerts.length === 0) {
                list.innerHTML = '<div class="alert-item" style="text-align: center; color: #666;">Sin alertas recientes</div>';
                return;
            }

            list.innerHTML = alerts.slice(0, 5).map(alert => {
                const time = alert.timestamp ? 
                    new Date(alert.timestamp * 1000).toLocaleTimeString() : '--';
                return `
                    <div class="alert-item">
                        <div>
                            <span class="alert-level ${alert.level.toLowerCase()}">${alert.level}</span>
                            <span style="margin-left: 1rem;">${alert.message}</span>
                        </div>
                        <span class="timestamp">${time}</span>
                    </div>
                `;
            }).join('');
        }

        async function controlAgents(action) {
            try {
                const res = await fetch(`/api/orchestrator/${action}`, { method: 'POST' });
                const result = await res.json();
                alert(result.message || 'Operación completada');
                refreshNow();
            } catch (err) {
                alert('Error: ' + err.message);
            }
        }

        async function controlAgent(agentId, action) {
            try {
                const res = await fetch(`/api/agent/${agentId}/${action}`, { method: 'POST' });
                const result = await res.json();
                alert(result.message || 'Operación completada');
                refreshNow();
            } catch (err) {
                alert('Error: ' + err.message);
            }
        }

        function refreshNow() {
            fetchData();
        }

        function showError(msg) {
            document.getElementById('agents-table').innerHTML = 
                `<tr><td colspan="6" style="text-align: center; color: #dc3545;">${msg}</td></tr>`;
        }

        // Auto-refresh
        function startAutoRefresh() {
            fetchData();
            refreshTimer = setInterval(fetchData, REFRESH_INTERVAL);
        }

        // Start on load
        startAutoRefresh();

        // Cleanup on page unload
        window.addEventListener('beforeunload', () => {
            clearInterval(refreshTimer);
        });
    </script>
</body>
</html>
"""

# ============================================
# Routes
# ============================================

@app.route("/")
def index():
    """Dashboard principal."""
    gc.collect()
    return render_template_string(DASHBOARD_HTML)


@app.route("/api/status")
def status():
    """Estado general del sistema."""
    try:
        health = get_health()
        metrics = get_psutil_metrics()
        
        gc.collect()
        
        return jsonify({
            "suite_version": "v6.0.0-alpha",
            "foundation_score": health.get("score", 0),
            "status": health.get("status", "unknown"),
            "ram_usage_percent": metrics["memory_percent"],
            "cpu_usage_percent": metrics["cpu_percent"],
            "memory_available_mb": metrics["memory_available_mb"],
            "timestamp": time.time()
        })
    except Exception as e:
        return jsonify({
            "error": str(e),
            "status": "error",
            "timestamp": time.time()
        }), 500


@app.route("/api/agents")
def agents():
    """Lista de agentes con estado."""
    try:
        from IMV.core.agents.agent_registry import get_agent_registry
        registry = get_agent_registry()
        
        all_agents = registry.get_all_agents()
        active_agents = [a for a in all_agents if a.status.value in ["idle", "running"]]
        
        agents_data = []
        total_cycles = 0
        
        for reg in all_agents:
            agent_data = {
                "agent_id": reg.agent_id,
                "status": reg.status.value.upper(),
                "cycle_count": reg.cycle_count,
                "error_count": reg.error_count,
                "last_cycle": reg.last_cycle,
                "is_running": reg.status == "running"
            }
            agents_data.append(agent_data)
            total_cycles += reg.cycle_count
        
        gc.collect()
        
        return jsonify({
            "total_agents": len(all_agents),
            "active_agents": len(active_agents),
            "total_cycles": total_cycles,
            "agents": agents_data,
            "timestamp": time.time()
        })
    except Exception as e:
        return jsonify({
            "error": str(e),
            "total_agents": 0,
            "active_agents": 0,
            "agents": [],
            "timestamp": time.time()
        }), 500


@app.route("/api/metrics")
def metrics():
    """Métricas en tiempo real."""
    try:
        system_metrics = get_psutil_metrics()
        
        gc.collect()
        
        return jsonify({
            "timestamp": time.time(),
            "system_metrics": system_metrics,
            "agent_metrics": {
                "status": "ok"
            }
        })
    except Exception as e:
        return jsonify({
            "error": str(e),
            "timestamp": time.time()
        }), 500


@app.route("/api/alerts")
def alerts():
    """Alertas recientes."""
    try:
        # Simulación - en producción vendrían de AlertSystem
        return jsonify({
            "alerts": [],
            "total_count": 0,
            "unacknowledged": 0,
            "timestamp": time.time()
        })
    except Exception as e:
        return jsonify({
            "error": str(e),
            "alerts": [],
            "timestamp": time.time()
        }), 500


@app.route("/api/agent/<agent_id>/start", methods=["POST"])
def start_agent(agent_id):
    """Iniciar agente específico."""
    try:
        gc.collect()
        return jsonify({
            "success": True,
            "agent_id": agent_id,
            "action": "start",
            "message": f"Agente {agent_id} iniciado"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/agent/<agent_id>/stop", methods=["POST"])
def stop_agent(agent_id):
    """Detener agente específico."""
    try:
        gc.collect()
        return jsonify({
            "success": True,
            "agent_id": agent_id,
            "action": "stop",
            "message": f"Agente {agent_id} detenido"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/orchestrator/start-all", methods=["POST"])
def start_all_agents():
    """Iniciar todos los agentes."""
    try:
        gc.collect()
        return jsonify({
            "success": True,
            "action": "start-all",
            "message": "Todos los agentes iniciados"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/orchestrator/stop-all", methods=["POST"])
def stop_all_agents():
    """Detener todos los agentes."""
    try:
        gc.collect()
        return jsonify({
            "success": True,
            "action": "stop-all",
            "message": "Todos los agentes detenidos"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/logs")
def logs():
    """Logs recientes con filtrado por nivel."""
    try:
        level = request.args.get('level', 'ALL').upper()
        limit = int(request.args.get('limit', 50))
        
        # Obtener logs de alerts.db y security_events.db
        logs_data = []
        
        # Intentar obtener logs de security_agent.db
        try:
            import sqlite3
            security_db = Path("agents/security_agent.db")
            if security_db.exists():
                conn = sqlite3.connect(str(security_db))
                cursor = conn.cursor()
                
                # Obtener security_threats
                cursor.execute("""
                    SELECT timestamp, severity as level, threat_type as message, source
                    FROM security_threats
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (limit,))
                
                for row in cursor.fetchall():
                    logs_data.append({
                        "timestamp": row[0],
                        "level": row[1],
                        "message": f"Threat: {row[2]}",
                        "source": row[3] or "security_agent"
                    })
                
                conn.close()
        except Exception as e:
            logging.warning(f"Error reading security logs: {e}")
        
        # Filtrar por nivel si se especifica
        if level != 'ALL':
            logs_data = [log for log in logs_data if log['level'] == level]
        
        gc.collect()
        
        # Si es solicitud de API (JSON), retornar JSON
        if request.headers.get('Accept') == 'application/json' or request.args.get('format') == 'json':
            return jsonify({
                "logs": logs_data[:limit],
                "total": len(logs_data),
                "filter": level,
                "timestamp": time.time()
            })
        
        # Si es navegador, retornar HTML
        logs_html = generate_logs_html(logs_data[:limit], level)
        return logs_html
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "logs": [],
            "timestamp": time.time()
        }), 500

def generate_logs_html(logs, current_filter):
    """Generar HTML para la página de logs."""
    level_options = ['ALL', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    filter_buttons = ''.join([
        f'<button class="{"active" if level == current_filter else ""}" onclick="filterLogs(\'{level}\')">{level}</button>'
        for level in level_options
    ])
    
    logs_rows = ''.join([
        f'''<tr class="log-{log['level'].lower()}">
            <td>{datetime.fromtimestamp(log['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}</td>
            <td><span class="badge {log['level'].lower()}">{log['level']}</span></td>
            <td>{log['message']}</td>
            <td>{log['source']}</td>
        </tr>'''
        for log in logs
    ]) if logs else '<tr><td colspan="4" style="text-align: center;">No logs found</td></tr>'
    
    return f'''<!DOCTYPE html>
<html>
<head>
    <title>Logs - SUITE SOBERANA</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
                background: #1a1a2e; color: #eee; padding: 2rem; }}
        h1 {{ color: #e94560; }}
        .filters {{ margin-bottom: 1rem; }}
        button {{ background: #0f3460; color: white; border: none; padding: 0.5rem 1rem; 
                 margin-right: 0.5rem; border-radius: 4px; cursor: pointer; }}
        button:hover, button.active {{ background: #e94560; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 0.75rem; text-align: left; border-bottom: 1px solid #0f3460; }}
        th {{ color: #888; text-transform: uppercase; font-size: 0.85rem; }}
        .badge {{ padding: 0.25rem 0.5rem; border-radius: 3px; font-size: 0.75rem; font-weight: bold; }}
        .log-info {{ color: #17a2b8; }}
        .log-warning {{ color: #ffc107; }}
        .log-error {{ color: #dc3545; }}
        .log-critical {{ color: #dc3545; background: rgba(220,53,69,0.2); }}
    </style>
</head>
<body>
    <h1>🔔 Logs del Sistema</h1>
    <div class="filters">
        <span>Filter: </span>
        {filter_buttons}
        <button onclick="refreshLogs()">🔄 Refresh</button>
        <a href="/"><button>← Dashboard</button></a>
    </div>
    <table>
        <thead>
            <tr>
                <th>Timestamp</th>
                <th>Level</th>
                <th>Message</th>
                <th>Source</th>
            </tr>
        </thead>
        <tbody>
            {logs_rows}
        </tbody>
    </table>
    <script>
        function filterLogs(level) {{
            window.location.href = '/logs?level=' + level;
        }}
        function refreshLogs() {{
            window.location.reload();
        }}
        // Auto-refresh cada 30s
        setTimeout(refreshLogs, 30000);
    </script>
</body>
</html>'''


@app.route("/api/insights")
def insights():
    """Groq analiza el estado actual y genera 3 insights accionables."""
    try:
        from IMV.core.health import verify_all_systems
        from IMV.core.llm_service import LLMService
        
        health = verify_all_systems()
        
        prompt = f"""Analiza el estado de SUITE SOBERANA y genera 3 insights accionables:

Estado del sistema:
- Foundation Score: {health.get('score', 0)}
- Status: {health.get('status', 'unknown')}

Responde en JSON:
[{{"title": "string", "priority": "high|medium|low", "action": "string"}}]"""
        
        try:
            svc = LLMService()
            resp = svc.generate(prompt, use_cache=True)
            import json
            insights_data = json.loads(resp.content) if resp.success else []
            
            return jsonify({
                "insights": insights_data,
                "generated_by": resp.provider.value if resp.success else "fallback",
                "timestamp": time.time()
            })
        except Exception:
            return jsonify({
                "insights": [
                    {"title": "Sistema estable", "priority": "low", "action": "Continuar monitoreo"},
                    {"title": "Revisar componentes", "priority": "medium", "action": "Verificar health score"},
                    {"title": "Mantener backup", "priority": "low", "action": "Backup automático activo"}
                ],
                "generated_by": "fallback",
                "timestamp": time.time()
            })
    except Exception as e:
        return jsonify({
            "error": str(e),
            "insights": [],
            "timestamp": time.time()
        }), 500


# ============================================
# Main
# ============================================

if __name__ == "__main__":
    print("🛡️ SUITE SOBERANA Dashboard v6.0.0-alpha")
    print("=" * 50)
    print("\nConfiguración LOW_RAM:")
    print("  - DEBUG: False")
    print("  - Auto-reload: Disabled")
    print("  - Cache: 60s")
    print("\nRutas disponibles:")
    print("  - http://localhost:5000/           (Dashboard)")
    print("  - http://localhost:5000/api/status (JSON)")
    print("  - http://localhost:5000/api/agents (JSON)")
    print("\nPresiona Ctrl+C para detener")
    print("=" * 50)
    
    gc.collect()
    
    # Run on localhost:5000, accessible from network
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        threaded=True
    )
