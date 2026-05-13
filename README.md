# Simulator Suite

Stress-test business ideas before committing resources. Two complementary modes, one plugin.

| Mode | Question | Method |
|------|----------|--------|
| **Monte Carlo** | What are the numbers? What's the probability range? | Probabilistic simulation — 10K+ iterations, KPI distributions, sensitivity ranking |
| **Customer Panel** | Will anyone buy this? Why or why not? | Synthetic personas — 5-round structured panel, Mom Test discipline, forced rankings |

Run them independently or together. Combined, they give you quantitative signal ("the math says 62% probability of hitting revenue target") and qualitative signal ("3 of 6 personas would block adoption on data risk grounds") — complementary, not redundant.

---

## Quick Start

1. **Clone this repo** and open the folder in Claude Code
2. **Check Monte Carlo dependencies:** `pip install numpy scipy pandas`
3. **Run:** `/simulate`

Claude will ask which mode and guide you from there.

---

## What Each Mode Produces

### Monte Carlo

| Output | File | Description |
|--------|------|-------------|
| Simulation contract | `simulation-contract.json` | JSON specification: variables, KPIs, distributions, correlations |
| Simulation code | `simulation.py` | Generated Python script (shown before execution) |
| Executive report | `executive-report.md` | KPI probabilities, sensitivity rankings, tail risk, actionable takeaways |

**Dependencies:** `numpy`, `scipy`, `pandas`
**Runtime:** ~5–30 seconds for 10,000 iterations

### Customer Panel

| Output | File | Description |
|--------|------|-------------|
| Panel brief | `panel/panel-brief.md` | What's being evaluated and why |
| Persona cards | `panel/personas/` | Individual activated persona files |
| Concept cards | `panel/concepts/` | Stimulus materials |
| Transcript | `panel/panel-transcript.md` | Full verbatim 5-round discussion |
| Results | `panel/panel-results.md` | Rankings, consensus map, adoption signals, confidence & limitations |

**Recommended panel size:** 10 personas for a full simulation, 4-6 for lightweight

### Both Modes Together

When you run Both, outputs land in a shared simulation folder:

```
simulations/YYYY-MM-DD-[name]/
├── monte-carlo/
│   ├── simulation-contract.json
│   ├── simulation.py
│   └── executive-report.md
├── panel/
│   ├── panel-brief.md
│   ├── personas/
│   ├── concepts/
│   ├── panel-transcript.md
│   └── panel-results.md
└── synthesis.md          ← bridges both signal types
```

---

## Commands

| Command | What It Does |
|---------|-------------|
| `/simulate` | Main entry point — ask for mode (Monte Carlo / Panel / Both) and run |
| `/build-personas` | Build activated personas without running a full panel |

---

## How `/simulate` Works

1. Asks which mode (or use arguments: `/simulate monte-carlo`, `/simulate panel`, `/simulate both`)
2. Asks for a short name → creates `simulations/YYYY-MM-DD-[name]/`
3. Gathers inputs for the chosen mode
4. Runs the simulation
5. Saves all outputs to the simulation folder
6. Offers follow-up: re-run with changes, dive into specific results, or run the complementary mode

---

## File Structure

```
simulator-suite/
├── CLAUDE.md                          # AI context and constraints
├── README.md                          # This file
├── .claude/
│   ├── commands/
│   │   ├── simulate.md                # Dispatcher — MC, Panel, or Both
│   │   └── build-personas.md          # Standalone persona builder
│   ├── rules/                         # Auto-loaded operating rules
│   │   ├── simulation-safety.md       # MC execution guardrails
│   │   └── simulation-guardrails.md   # Panel oracle trap, Mom Test, fidelity
│   ├── skills/
│   │   ├── monte-carlo-simulator/     # 7-step MC pipeline + harness.py
│   │   ├── panel-simulation/          # 5-round panel methodology
│   │   └── persona-building/          # 8-phase persona construction
│   └── templates/                     # Document templates
└── simulations/                       # Your simulation outputs
    └── _template/                     # Reference structure
```

---

## Methodology

### Monte Carlo — 7-Step Pipeline

1. **Generate Contract JSON** — Defines variables, KPIs, distributions, correlations
2. **Validate Contract** — Structural check before code generation
3. **Estimate Distributions** — Beta, Normal, Triangular, Lognormal per variable type
4. **Generate Python Code** — Standalone script shown to user before execution
5. **Execute via Harness** — `harness.py` runs code, enforces caps, returns structured JSON
6. **Analyze Results** — KPI probabilities, sensitivity, tail risk
7. **Write Executive Report** — Neutral, evidence-based, decision-ready

**Technical details:**
- Correlation method: Gaussian copula (multivariate_normal + inverse CDF)
- Max iterations: 50,000 (harness-enforced)
- Max retries on failure: 2
- Allowed libraries: `numpy`, `scipy`, `pandas` only

### Customer Panel — 5 Rounds

| Round | Purpose |
|-------|---------|
| **1. Context Setting** | Personas share current challenges and what "great" looks like — no concepts yet |
| **2. Individual Reactions** | Each persona evaluates each concept (Mom Test discipline: no pitching) |
| **3. Deep Dive** | Pre-mortem, adoption barriers, combination proposals (top 3 concepts) |
| **4. Forced Ranking** | Every persona ranks ALL concepts, no ties, trade-off rationale required |
| **5. Cross-Panel Discussion** | Personas engage each other on disagreements; final verdicts: Advance / Refine / Park / Kill |

**Persona archetypes** (10-persona panel):
2 Champions, 2 Skeptics, 2 Pragmatists, 2 Strategists, 2 End Customers

---

## Guardrails

**Monte Carlo:**
- Generated code is always shown before execution
- KPI column names must match contract (snake_case)
- All simulation output returns a pandas DataFrame — harness handles statistics

**Customer Panel:**
- No oracle-trap language: "customers will..." is prohibited → use "the panel surfaced..."
- No false consensus — persona agreement must be grounded in their card attributes
- Every results file requires a Confidence & Limitations section
- Cheerleading panels flagged (all personas 8+/10, no pushback)

---

## Tips

- **Start with Monte Carlo if you have a numerical hypothesis** (adoption rate, revenue target, price sensitivity). It's faster and the contract forces you to make assumptions explicit.
- **Start with Panel if you're unsure who buys it or why.** Persona building surfaces the stakeholder map before you model numbers.
- **Run Both for anything you're seriously considering building.** The synthesis doc is where the most useful signal lives — what the numbers say vs. what the people say, and where they diverge.
- **Treat panel output as hypotheses, not findings.** The panel surfaces what to test with real customers, not what real customers think.
- **Save your personas.** Activated persona cards can be reused across multiple simulations. Build a library as you go.
