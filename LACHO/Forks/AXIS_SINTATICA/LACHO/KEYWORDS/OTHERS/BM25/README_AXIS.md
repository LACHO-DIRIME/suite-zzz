# BM25 - READ_AXIS.md
## Módulo KEYWORDS - LACHO AXIS SINTATICA

### 📋 **Identificación del Módulo**
- **Nombre:** BM25
- **Biblioteca:** KEYWORDS
- **Tipo:** Algoritmo de Ranking
- **Delimitador:** Sin delimitador especial (KEYWORDS nativo)
- **Ubicación:** OTHERS (implementación técnica)
- **Función:** Ranking de documentos por relevancia

### 🎯 **Función Principal**
Algoritmo BM25 para ranking de documentos por relevancia. Sistema probabilístico de recuperación de información basado en frecuencia de términos.

### ⚙️ **Características Operativas**
- **Ranking probabilístico:** Puntuación basada en relevancia estadística
- **Term frequency:** Frecuencia de términos en documentos
- **Inverse document frequency:** Ponderación de términos raros
- **Document length normalization:** Normalización por longitud

### 🔗 **Relaciones con Otros Módulos**
- **BEHAVIORAL_RAG:** Complemento para ranking de patrones
- **COGNITIVE_RAG:** Ranking semántico complementario
- **GREEN-KNOWLEDGE:** Filtrado previo al ranking
- **stat_onto:** Análisis estadístico de resultados

### 📊 **Métricas y Umbrales**
- **Scalar mínimo:** 0.88 para operaciones de ranking
- **Precision:** ≥ 0.90 en rankings relevantes
- **Recall:** ≥ 0.85 de recuperación de documentos relevantes
- **Speed:** < 100ms para ranking de 1000 documentos

### 🛠️ **Implementación Técnica**
- **Base:** Algoritmo BM25 estándar con mejoras soberanas
- **Indexing:** Índice invertido de términos y documentos
- **Scoring:** Fórmula BM25 con parámetros optimizados
- **Optimization:** Cache y precomputación de rankings

### 📝 **Ejemplos de Uso**
```
# Calcular score BM25
bm25_score = BM25.calculate_score(query, document)

# Ranking de documentos
ranked_docs = BM25.rank_documents(query, document_collection)

# Actualizar índice
BM25.update_index(new_documents)
```

### 🔍 **Estado Actual**
- **Versión:** V1.4 estable
- **Integración:** Completa con sistema RAG
- **Mantenimiento:** Activo con optimización de parámetros
- **Dependencias:** BEHAVIORAL_RAG, COGNITIVE_RAG, stat_onto

### 🏛️ **Contexto Histórico**
- **Origen:** Algoritmo clásico de recuperación de información
- **Evolución:** Desde implementación básica hasta sistema optimizado
- **Importancia:** Fundamental para ranking de documentos
- **Relevancia:** Crítico para recuperación eficiente

### 📊 **Fórmula BM25**
```
BM25(q,d) = Σ IDF(qi) × (f(qi,d) × (k1+1)) / (f(qi,d) + k1 × (1-b+b×|d|/avgdl))

Donde:
- f(qi,d): frecuencia del término qi en documento d
- |d|: longitud del documento d
- avgdl: longitud promedio de documentos
- k1, b: parámetros de control (típicamente k1=1.2, b=0.75)
- IDF(qi): inverse document frequency del término qi
```

### 🔍 **Características del Algoritmo**
- **Probabilístico:** Basado en modelo probabilístico de relevancia
- **Adaptable:** Parámetros ajustables según dominio
- **Eficiente:** Rápido cálculo de scores
- **Robusto:** Funciona bien con diferentes tipos de documentos

### 📈 **Optimizaciones Soberanas**
- **Context weighting:** Ponderación según contexto soberano
- **Term boosting:** Énfasis en términos clave del sistema
- **Document filtering:** Pre-filtrado de documentos no relevantes
- **Semantic integration:** Complemento con análisis semántico

### 🎯 **Aplicaciones Prácticas**
- **Document retrieval:** Recuperación de documentos relevantes
- **Search ranking:** Ordenamiento de resultados de búsqueda
- **Recommendation systems:** Sistemas de recomendación
- **Content filtering:** Filtrado basado en relevancia

---
**Creado:** 2026-03-24  
**Biblioteca:** KEYWORDS  
**Eje:** AXIS SINTATICA  
**Sistema:** LACHO-DIRIME  
**Ubicación:** OTHERS (implementación técnica)  
**Función:** Ranking Probabilístico de Documentos
