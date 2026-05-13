# Simulation Safety Rules

These rules apply when executing Monte Carlo simulations via the monte-carlo-simulator skill.

## Execution Guardrails

- **Allowed libraries only:** numpy, scipy, pandas, json, re, warnings. No filesystem access, network calls, or subprocess spawning in generated simulation code.
- **Iteration cap:** Maximum 50,000 simulations per run. The harness enforces this.
- **Retry limit:** Maximum 2 retries on execution failure. After 2 failures, report the error to the user.
- **Dependency check:** Before first execution, verify numpy, scipy, and pandas are importable. If missing, inform the user and provide install instructions (`pip install numpy scipy pandas`).
- **Temp files:** Generated simulation scripts are written to `/tmp/mc_sim_*.py`. These are ephemeral and can be cleaned up after execution.
- **No secrets:** Generated code must never include API keys, credentials, or PII.
- **Code review:** The generated Python code is visible to the user before execution. If the user has concerns, address them before running.
