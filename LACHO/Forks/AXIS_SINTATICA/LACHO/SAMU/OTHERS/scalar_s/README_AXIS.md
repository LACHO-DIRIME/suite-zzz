# scalar_s - READ_AXIS.md
## Módulo SAMU - LACHO AXIS SINTATICA

### 📋 **Identificación del Módulo**
- **Nombre:** scalar_s
- **Biblioteca:** SAMU
- **Tipo:** Métrica Escalar Soberana
- **Delimitador:** Sin delimitador especial (SAMU nativo)
- **Función:** Métrica principal de estado del sistema

### 🎯 **Función Principal**
Cálculo y gestión del Scalar S, métrica principal de salud y soberanía del sistema LACHO. Indicador clave de rendimiento y estado actual.

### ⚙️ **Características Operativas**
- **Scalar S calculation:** valid/total × (1-unresolved/10)
- **lacho_score breakdown:** verde×0.5 + valid×0.3 + nudos×0.2
- **delta_Ψ fórmula:** valor_soberano - costo + impacto
- **docs_244:** boost_crit×2.5 · BM25 query

### 🔗 **Relaciones con Otros Módulos**
- **stat_onto:** Complemento estadístico para análisis
- **CEO ALPHA:** Integración con sistema de decisión
- **ELPULSAR:** Pipeline de cálculo de scores
- **SAMU:** Validación soberana de métricas

### 📊 **Métricas y Umbrales**
- **Rango:** 0.0 - 1.0 (escala soberana)
- **Umbral mínimo:** 0.88 para operaciones estándar
- **Umbral crítico:** 0.70 para alertas
- **Target óptimo:** ≥ 0.95 para operaciones críticas

### 🛠️ **Implementación Técnica**
- **Base:** Motor matemático de cálculo escalar
- **Componentes:** valid, total, unresolved ratios
- **Fórmula:** S = valid/total × (1-unresolved/10)
- **Persistencia:** Registro histórico de evolución

### 📝 **Ejemplos de Uso**
```
# Calcular Scalar S actual
current_s = scalar_s.calculate()

# Analizar breakdown de lacho_score
score_breakdown = scalar_s.lacho_score_breakdown()

# Evaluar delta Psi
delta_psi = scalar_s.calculate_delta_psi()
```

### 🔍 **Estado Actual**
- **Versión:** V2.1 estable
- **Integración:** Completa con ecosistema de métricas
- **Mantenimiento:** Activo con optimización de fórmulas
- **Dependencias:** stat_onto, CEO ALPHA, ELPULSAR

### 🏛️ **Contexto Histórico**
- **Origen:** Métrica fundamental del sistema LACHO
- **Evolución:** Desde simple ratio hasta sistema completo
- **Importancia:** Indicador principal de salud soberana
- **Relevancia:** Crítico para todas las decisiones del sistema

### 📊 **Componentes del Scalar S**
- **valid/total:** Proporción de operaciones válidas
- **unresolved:** Elementos pendientes de resolución
- **lacho_score:** Puntuación compuesta del sistema
- **delta_Ψ:** Cambio en el potencial soberano

### 🔄 **Fórmula Principal**
```
Scalar S = (valid_operations / total_operations) × (1 - unresolved_items/10)
```

### 📈 **Interpretación de Valores**
- **S ≥ 0.95:** Estado óptimo · operaciones críticas permitidas
- **0.88 ≤ S < 0.95:** Estado saludable · operaciones estándar
- **0.70 ≤ S < 0.88:** Estado de alerta · monitoreo intensivo
- **S < 0.70:** Estado crítico · intervención requerida

### 🎯 **Aplicaciones Prácticas**
- **Decisiones CEO ALPHA:** Umbral para operaciones importantes
- **GATE operations:** Condición para apertura de puertas
- **SAMU deliberation:** Base para decisiones soberanas
- **System health:** Indicador principal de estado

---
**Creado:** 2026-03-24  
**Biblioteca:** SAMU  
**Eje:** AXIS SINTATICA  
**Sistema:** LACHO-DIRIME  
**Función:** Métrica Escalar Soberana  
**Fórmula:** S = valid/total × (1-unresolved/10)
