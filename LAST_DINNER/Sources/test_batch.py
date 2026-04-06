from last_dinner.core import LastDinner
from last_dinner.theater import LDTheaterRunner

ld = LastDinner()
session = ld.open_session("22887190JPB")
runner = LDTheaterRunner(ld)

results = runner.run_batch(session.id)  # 5 secuencias soberanas
print("batch results:", len(results))
for r in results:
    print(f"  {r['sequence'][:30]:30} valid={r['valid']} score={r['score']}")

summary = runner.get_summary()
print("summary:", summary)
assert summary["total"] == 5
assert summary["valid"] >= 4, f"Al menos 4/5 deben ser válidas, got {summary['valid']}"
print("run_batch OK")
