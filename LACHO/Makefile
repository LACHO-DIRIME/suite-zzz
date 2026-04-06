# LACHO Makefile - Trust + Social
# Tokens mínimos - comandos agrupados

.PHONY: help trust social status

help:
	@echo "LACHO - Trust + Social"
	@echo "trust-all - 8 trust entries"
	@echo "social-all - 5 social entries"

trust-all: trust-term trust-scope trust-scenario trust-event
	@echo "✅ Trust completo"

social-all: social-chair social-scheduler social-drip social-note
	@echo "✅ Social completo"

status:
	@echo "Trust: $$(ls TRUST/ 2>/dev/null | wc -l)"
	@echo "Social: $$(ls SOCIAL/ 2>/dev/null | wc -l)"

# Trust (4 principales)
trust-term:
	@mkdir -p TRUST/TERM
	@echo "TRUST[TERM]: $$(date)" > TRUST/TERM/term_$$(date +%s).trust

trust-scope:
	@mkdir -p TRUST/SCOPE
	@echo "TRUST[SCOPE]: $$(date)" > TRUST/SCOPE/scope_$$(date +%s).trust

trust-scenario:
	@mkdir -p TRUST/SCENARIO
	@echo "TRUST[SCENARIO]: $$(date)" > TRUST/SCENARIO/scenario_$$(date +%s).trust

trust-event:
	@mkdir -p TRUST/EVENT
	@echo "TRUST[EVENT]: $$(date)" > TRUST/EVENT/event_$$(date +%s).trust

# Social (4 principales)
social-chair:
	@mkdir -p SOCIAL/CHAIR
	@echo "SOCIAL{CHAIR}: $$(date)" > SOCIAL/CHAIR/chair_$$(date +%s).social

social-scheduler:
	@mkdir -p SOCIAL/SCHEDULER
	@echo "SOCIAL{SCHEDULER}: $$(date)" > SOCIAL/SCHEDULER/scheduler_$$(date +%s).social

social-drip:
	@mkdir -p SOCIAL/DRIP
	@echo "SOCIAL{DRIP}: $$(date)" > SOCIAL/DRIP/drip_$$(date +%s).social

social-note:
	@mkdir -p SOCIAL/NOTE
	@echo "SOCIAL{NOTE}: $$(date)" > SOCIAL/NOTE/note_$$(date +%s).social
