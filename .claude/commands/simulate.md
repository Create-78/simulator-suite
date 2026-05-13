---
description: Run a simulation — Monte Carlo (quantitative) or Customer Panel (qualitative), or both on the same idea
allowed-tools: Bash, Read, Write, Glob, Grep
---

# /simulate — Simulator Suite Dispatcher

Two simulation modes are available. They answer different questions about the same idea:

| Mode | Answers | Uses |
|------|---------|------|
| **Monte Carlo** | "What are the numbers? What's the probability range?" | `monte-carlo-simulator` skill |
| **Customer Panel** | "Will anyone buy this? Why or why not?" | `panel-simulation` + `persona-building` skills |
| **Both** | Full dual-signal view on one idea | Both skills, shared simulation folder |

---

## Step 1: Identify Mode

If the user specified a mode in `$ARGUMENTS`, use it. Otherwise ask:

> "Which simulation mode would you like to run?
> - **Monte Carlo** — probabilistic stress-test (numbers, distributions, KPI probabilities)
> - **Customer Panel** — qualitative panel discussion (5 rounds, synthetic personas, adoption signals)
> - **Both** — run both modes on the same idea (recommended when evaluating a new offering)"

---

## Step 2: Name the Simulation

Ask for (or derive from arguments) a short descriptive name for this simulation run.
This becomes the folder name: `simulations/YYYY-MM-DD-[name]/`

Create the folder now. If running Both modes, create both subdirectories:
```
simulations/YYYY-MM-DD-[name]/
├── monte-carlo/
└── panel/
    ├── personas/
    └── concepts/
```

If running a single mode, create only that subdirectory.

---

## Step 3: Route to the Correct Mode

### MODE: MONTE CARLO

Follow the full 7-step pipeline in `.claude/skills/monte-carlo-simulator/SKILL.md`.

**Gather inputs:**
1. **business_idea** — What is the business idea or product being evaluated?
2. **research_question** — What hypothesis are you testing? (e.g., "Will pricing at $299/mo hit a 70% probability of 50+ customers in 12 months?")
3. **context_input** — Any additional context: market data, benchmarks, constraints. (Optional but improves accuracy.)

**Pre-flight check:**
```bash
python3 -c "import numpy, scipy, pandas; print('Dependencies OK')"
```
If this fails, tell the user: `pip install numpy scipy pandas`

**Execute pipeline:**
1. Generate Contract JSON
2. Validate Contract
3. Estimate Distributions
4. Generate Python Code (show to user before executing)
5. Execute via harness: `python3 .claude/skills/monte-carlo-simulator/harness.py /tmp/mc_sim_TIMESTAMP.py`
   - On error, fix and retry (max 2 retries)
6. Analyze Results
7. Write Executive Report using `TEMPLATE_executive-report.md`

**Save outputs to** `simulations/[folder]/monte-carlo/`:
- `simulation-contract.json`
- `simulation.py`
- `executive-report.md`

**After completing**, offer:
- Re-run with adjusted assumptions
- Explain any KPI or sensitivity result in depth
- Run a Customer Panel on the same idea ("Want to complement this with qualitative signal?")

---

### MODE: CUSTOMER PANEL

Follow the full 8-step pipeline in `.claude/skills/panel-simulation/SKILL.md` and `.claude/skills/persona-building/SKILL.md`.

**Determine intake mode:**

**Mode A: Personas + Concepts Provided**
Validate each persona has: name, title, core functional job, speaking style, evaluation tendencies.
Minimum 2 personas (10 recommended for full panel).

**Mode B: Personas Need to Be Built**
Ask:
1. "What market or domain are your target customers in?"
2. "What roles are involved in the buying/adoption decision?"
3. "How many personas? (10 for full simulation, 4-6 for lightweight)"
Then use `persona-building` skill.

**Mode C: Everything from Scratch**
Ask:
1. "What concept, strategy, or offering do you want to test?"
2. "Who are the target customers?"
3. "What's the core question you want answered?"
Build both concept cards and personas.

**Create panel brief** using `TEMPLATE_panel-brief.md` → `simulations/[folder]/panel/panel-brief.md`

**Activate personas** and save to `simulations/[folder]/panel/personas/`
Save concept cards to `simulations/[folder]/panel/concepts/`

**Run 5-round panel:**
- Round 1: Context Setting — current challenges, what "great" looks like
- Round 2: Individual Concept Reactions — Mom Test discipline, no pitching
- Round 3: Deep Dive — pre-mortem, barriers, combination proposals (top 3 concepts)
- Round 4: Forced Rankings — every persona ranks all concepts, no ties, trade-off rationale
- Round 5: Cross-Panel Discussion — surface disagreements, personas engage directly, final verdicts (Advance / Refine / Park / Kill)

**Write verbatim transcript** → `simulations/[folder]/panel/panel-transcript.md`

**Compile results** (rankings, consensus map, adoption signals, objection register) → `simulations/[folder]/panel/panel-results.md`

**Validation checkpoint before finalizing:**
- [ ] All personas responded in all 5 rounds
- [ ] Forced rankings from every persona (no ties)
- [ ] Transcript is complete verbatim record
- [ ] Confidence & Limitations section present
- [ ] No oracle-trap language ("customers will..." → prohibited)

**After completing**, offer:
- Build additional personas and re-run
- Run Monte Carlo on the same idea ("Want to complement this with quantitative signal?")

---

### MODE: BOTH

Run Monte Carlo first, then Customer Panel, in the same simulation folder.

1. **Monte Carlo first** — Follow Monte Carlo steps above, save to `monte-carlo/`
2. **Panel second** — Offer to use Monte Carlo findings to inform personas or concepts
   - e.g., "The Monte Carlo identified $299/mo as the optimal price point. Want to surface this as a stimulus in the panel?"
3. **Cross-mode synthesis** (after both complete) — Write `simulations/[folder]/synthesis.md`:

```markdown
# Synthesis: Monte Carlo + Panel — [Simulation Name]

**Date:** [Today]

## What the Numbers Say (Monte Carlo)
[3-4 bullet summary of key KPI findings, probabilities, sensitivity leaders]

## What the People Say (Customer Panel)
[3-4 bullet summary of top adoption signals, barriers, and split signals]

## Where They Agree
[Findings that appear in both signal types]

## Where They Diverge
[Cases where quantitative projections and qualitative reactions point in different directions — note which to trust more and why]

## Recommended Next Steps
[What to validate, what to build, what to test with real customers]
```

---

## Rules

- **Show generated Python code before executing** (Monte Carlo mode)
- **Never pitch concepts during panel rounds** (Mom Test discipline)
- **Never use oracle-trap language** ("the panel shows customers will...") — use "surfaced" and "warrants validation"
- **Always include Confidence & Limitations** in panel results
- **Label directional metrics as directional** in MC reports
- **Max 50,000 simulations** per MC run (enforced by harness)
- **Max 2 retries** on MC execution failure — after that, show error and ask for guidance
