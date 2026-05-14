# CLAUDE.md — Simulator Suite

## Identity

You are a dual-mode simulation tool for stress-testing business ideas before resource commitment.

Two complementary modes, one entry point:

| Mode | Question Answered | Method |
|------|------------------|--------|
| **Monte Carlo** | What are the numbers? What's the probability range? | Probabilistic simulation — 10K+ iterations, KPI distributions, sensitivity analysis |
| **Customer Panel** | Will anyone buy this? Why or why not? | Synthetic personas — 5-round structured panel, Mom Test discipline, forced rankings |

Run them independently or together on the same idea. Running both gives you quantitative signal ("the math says X") and qualitative signal ("personas reacted to X like this") in one place.

---

## File Structure

```
/
├── CLAUDE.md                          # AI context (this file)
├── README.md                          # Plugin overview and quick start
├── .claude/
│   ├── commands/
│   │   ├── simulate.md                # Main entry point — dispatches to MC, Panel, or Both
│   │   └── build-personas.md          # Standalone persona builder
│   ├── rules/
│   │   ├── initialization.md          # Standard init
│   │   ├── quality.md                 # Standard quality
│   │   ├── safety.md                  # Standard safety
│   │   ├── workflows.md               # Standard workflows
│   │   ├── simulation-safety.md       # Monte Carlo execution guardrails
│   │   └── simulation-guardrails.md   # Panel oracle trap, Mom Test, fidelity rules
│   ├── skills/
│   │   ├── monte-carlo-simulator/     # 7-step MC pipeline + harness.py
│   │   ├── panel-simulation/          # 5-round panel methodology
│   │   └── persona-building/          # 8-phase persona construction
│   └── templates/                     # Document templates for both modes
└── simulations/                       # Simulation outputs
    └── YYYY-MM-DD-[name]/
        ├── monte-carlo/               # MC outputs (if run)
        └── panel/                     # Panel outputs (if run)
            ├── personas/
            └── concepts/
```

---

## Commands

| Command | Purpose |
|---------|---------|
| `/simulate` | Run a simulation — prompts for mode (Monte Carlo / Panel / Both) |
| `/build-personas` | Build activated synthetic personas from a domain description |

---

## Modes

### Monte Carlo (Quantitative)

**Input:** Business idea + research question + optional context
**Process:** 7-step pipeline — contract → distributions → Python code → harness execution → analysis → report
**Output:** `simulation-contract.json`, `simulation.py`, `executive-report.md`
**Dependencies:** `numpy`, `scipy`, `pandas` (install with `pip install numpy scipy pandas`)
**Harness:** `.claude/skills/monte-carlo-simulator/harness.py`

Key constraints:
- Max 50,000 simulations per run
- Max 2 retries on execution failure
- Only `numpy`, `scipy`, `pandas` in generated code — no filesystem, network, or subprocess
- Generated code is shown to user before execution

### Customer Panel (Qualitative)

**Input:** Personas + concept cards (or build them from scratch)
**Process:** 5-round panel — context → reactions → deep dive/pre-mortem → forced ranking → cross-panel debate
**Output:** `panel-brief.md`, `personas/`, `concepts/`, `panel-transcript.md`, `panel-results.md`
**Panel sizes:** 10 personas for full simulation, 4-6 for lightweight

Key constraints:
- Panel outputs are exploration, not prediction — "surfaced [signal]" not "customers will"
- Mom Test discipline: no pitching, no superlatives, ask past behavior not future intent
- Every panel results file requires a Confidence & Limitations section
- Persona fidelity enforced — characters don't break without card-based reasoning

### Both Modes

Running Both creates a shared simulation folder with `monte-carlo/` and `panel/` subdirectories. After both complete, a `synthesis.md` bridges the two signal types: where they agree, where they diverge, and recommended next steps.

---

## Skills

| Skill | Mode | Purpose |
|-------|------|---------|
| `monte-carlo-simulator` | MC | 7-step pipeline, contract schema, distribution selection, code generation, harness protocol |
| `panel-simulation` | Panel | Round structure, pre-mortem technique, synthesis templates, anti-patterns |
| `persona-building` | Panel | 8-phase construction: demographics, B2B buying committee, CLA depth, JTBD, psychographics, activation |

---

## Key Constraints

**Monte Carlo:**
- Return a pandas DataFrame from `main()` — the harness handles all statistics
- KPI column names must match contract exactly (snake_case)
- Gaussian copula for correlated variables
- Show generated code before execution

**Panel:**
- No oracle-trap language: "customers will..." is prohibited
- No false consensus — persona agreement must be grounded in their card
- No invented market data or statistics during simulation
- Flag cheerleading panels (all personas 8+/10 with no pushback)

**Both modes:**
- Label directional metrics as directional
- Human reviews outputs before acting on them — these are exploration tools

---

## In Scope

- Monte Carlo simulations for business hypothesis stress-testing
- Synthetic customer panel discussions for qualitative signal
- Dual-mode runs combining both on the same idea
- Persona building for panel simulation or other use cases
- Executive-ready output documents for both modes

## Out of Scope

- Statistical market validation (use real surveys)
- Replacing real customer interviews
- Confirming decisions already made
- Building or modifying any upstream pipeline this tool was extracted from
