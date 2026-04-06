# AXES SPEC — 11 Ejes de Análisis 10197216LCH
## Versión: 1.0 · Fecha: 01/04/2026

## Descripción
Cada eje mapea una biblioteca soberana 10197216LCH y analiza
contenido según sus keywords y reglas de violación.

## Ejes implementados

| Eje | Scalar Min | Keywords clave | Violación detectada |
|-----|-----------|----------------|---------------------|
| TRUST | 0.92 | FOUNDATION, scope, term, seal | POLLUTE, MANIPULATE |
| GATE | 0.82 | filter, block, UF, access | BYPASS |
| SAMU | 0.88 | audit, log, scalar, RED-REGRET | UNLOGGED op |
| CRYPTO | 0.88 | hash, encrypt, sign, NIST | PLAIN_TEXT |
| STACKING | 0.85 | cristal, UF, stack, build | — |
| SOCIAL | 0.80 | relay, node, governance | — |
| METHOD | 0.80 | equation, algorithm, operator | — |
| ACTIVITY | 0.80 | workflow, process, automate | — |
| WORK | 0.80 | task, complete, actuator | — |

## Ejes adicionales (soberanos)

| Eje | Scalar Min | Keywords clave | Nota |
|-----|-----------|----------------|------|
| KEYWORDS | 0.75 | BM25, RAG, corpus, token | Motor de búsqueda |
| CJK | 0.70 | 空聽數, MU KU WU, unicode | Soberanía lingüística |

## Total: 11 ejes — cobertura completa del sistema 10197216LCH

## Uso básico
```python
from TOOLS.axes.axes_runner import AxesRunner
runner = AxesRunner()
result = runner.run(content)
# result['aggregate_score']: 0.0-1.0
# result['axes_passed']: cuántos ejes pasaron
```

## Pipeline recomendado
Scanner → Axes → Graph
1. Scanner tokeniza el contenido
2. AxesRunner evalúa cada eje
3. LangGraph mapea dependencias entre ejes que pasan
