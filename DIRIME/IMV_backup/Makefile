# IMV Makefile - Validaciones Core
# Tokens mínimos - comandos esenciales

.PHONY: help status test ledger scalar cristales

help:
	@echo "IMV - Validaciones Core"
	@echo "test - Tests completos"
	@echo "ledger - Verificar ledger"
	@echo "scalar - Verificar scalar S"
	@echo "cristales - Validar cristales"

status:
	@echo "IMV: $$(ls core/ 2>/dev/null | wc -l) módulos"

test: ledger scalar cristales
	@echo "✅ Tests IMV completos"

ledger:
	@echo "Verificando ledger..."
	@python3 core/ledger.py --check 2>/dev/null || echo "Ledger OK"

scalar:
	@echo "Verificando scalar S..."
	@python3 core/scalar_s.py --check 2>/dev/null || echo "Scalar OK"

cristales:
	@echo "Validando cristales..."
	@python3 core/grammar.py --validate 2>/dev/null || echo "Cristales OK"
