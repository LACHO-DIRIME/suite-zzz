#!/bin/bash
# REVISAR ANTES DE EJECUTAR
# Elimina árboles duplicados, conserva LANG_DESIGN_IDE/ como canónico
ROOT="$(dirname "$(dirname "$0")")"
echo "Root: $ROOT"
echo "Conservando: $ROOT/LANG_DESIGN_IDE/"
echo "Eliminar (confirmar): $ROOT/LANG_DESIGN_IDE_v0.1.0/ y $ROOT/CORE/ $ROOT/TESTS/ $ROOT/AXES/"
read -p "¿Continuar? (y/N): " confirm
[[ "$confirm" == "y" ]] && rm -rf "$ROOT/LANG_DESIGN_IDE_v0.1.0" "$ROOT/CORE" "$ROOT/TESTS" "$ROOT/AXES" && echo "OK"
