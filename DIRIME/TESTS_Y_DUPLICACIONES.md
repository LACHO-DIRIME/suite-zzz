# DUPLICACIONES Y TESTS FALLIDOS - REPORTE PRIORIDAD
# Fecha: 2026-04-05
# Prioridad: Pasar tests y verificar stats OK

## Duplicaciones Marcadas (NO ELIMINAR)

### 1. IMV en Working/DIRIME/ (Código ZIP prioritario)
```
Working/DIRIME/IMV/                    ✅ CÓDIGO LIMPIO - 68 PY del ZIP
Working/DIRIME/IMV_backup/             ⚠️ BACKUP - Mantener
```

### 2. IMV en SUITE_ZZZ (Datos históricos)
```
SUITE_ZZZ/TRABAJO_COMPRIMIDO_INTERNO/DIRIME ACTUAL/IMV/  ⚠️ DUPLICADO - 143 PY + sovereign.db 167KB
```

### 3. Bases de Datos
```
Working/DIRIME/IMV/data/sovereign.db    ❌ CORRUPTA/VACÍA (0 bytes efectivos)
SUITE_ZZZ/.../IMV/data/sovereign.db    ✅ 167KB CON DATOS HISTÓRICOS
```

## Tests Fallidos (5) - Requieren Datos en sovereign.db

| Test | Requisito | Error Actual |
|------|-----------|--------------|
| `test_ledger_stats_retorna` | transactions > 0 | ❌ 0 transacciones |
| `test_ledger_blue_green` | blue/green counts | ❌ Sin cristales |
| `test_ledger_cristales_40` | crystals >= 40 | ❌ 0 cristales |
| `test_tomo_assign` | TOMO_IDs asignados | ❌ Sin datos |
| `test_notaria_scalar` | scalar_s >= 0.20 | ❌ S = 0.0 |

## Solución Prioritaria para Stats OK

### Opción A: Copiar sovereign.db de SUITE_ZZZ (Rápido)
```bash
cp "SUITE_ZZZ/TRABAJO_COMPRIMIDO_INTERNO/DIRIME ACTUAL/IMV/data/sovereign.db" \
   Working/DIRIME/IMV/data/
```
- ✅ Ventaja: Datos históricos inmediatos (167KB)
- ⚠️ Riesgo: Posible incompatibilidad de schema con código ZIP
- 🎯 Resultado: Potencialmente 40+ cristales, S > 0.20

### Opción B: Generar Datos Sintéticos (Seguro)
- Procesar 121 archivos .lacho del SUITE_ZZZ
- Generar cristales automáticamente
- Llenar sovereign.db con datos coherentes
- 🎯 Resultado: Tests pasan, pero toma tiempo

## Recomendación

**PASO INMEDIATO:** Probar Opción A (copiar DB histórica)
- Si funciona: Tests pasan inmediatamente
- Si falla: Revertir y proceder con Opción B

**¿Procedo a copiar la base de datos histórica de SUITE_ZZZ a Working/DIRIME/IMV/data/?**
