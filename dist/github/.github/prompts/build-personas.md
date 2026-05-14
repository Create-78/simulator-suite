# /build-personas — Build Activated Synthetic Personas

Build a set of rich, research-grounded synthetic customer personas ready for panel simulation or concept testing.

## Arguments

- `$ARGUMENTS` — (Optional) Domain, market, or context description (e.g., "mid-market CFO buying committee for AI analytics tools"). If not provided, ask.

## Instructions

You are building standalone personas that can be used in any simulation. Use the `persona-building` skill for the full methodology.

### Step 1: Gather Context

Ask the user (minimum questions to unblock):

1. **"What domain or market are the target customers in?"** — Industry, company size, geography
2. **"What roles matter for this audience?"** — Titles, buying committee positions, decision-makers
3. **"How many personas do you need?"** — Default: 10 for full panel, 4-6 for lightweight
4. **"What will these personas be used for?"** — Panel simulation, concept testing, strategy evaluation, workshop prep

### Step 2: Build Personas

For each persona, follow the `persona-building` skill phases:

1. **Demographic scaffold** — Name, title, org type, tenure, region
2. **Forrester B2B framework** — Business context, quantified pain points, success criteria
3. **Buying committee mapping** — Role, power, allies, tensions
4. **CLA depth layers** — Litany, Systems, Worldview, Myth/Metaphor
5. **Jobs-to-be-Done** — Core job, related jobs, emotional jobs, underserved outcomes
6. **Psychographic depth** — Decision style, beliefs, frustrations, role pressures, professional norms
7. **Trend exposure** — Relevant trends, impact, persona's stance
8. **Activation context** — Speaking style, evaluation style, triggers

**Citation discipline:** Ground every persona in cited research. Minimum 3-5 distinct sources per persona. Label unsourced attributes as "assumed — needs validation."

### Step 3: Ensure Group Dynamics

If building for a panel:

**Archetype distribution** (10-persona panel):
- 2 Champions — enthusiastic, early adopters
- 2 Skeptics — evidence-driven, resist hype
- 2 Pragmatists — implementation-focused, ROI-minded
- 2 Strategists — big-picture, competitive positioning
- 2 End Customers — day-to-day users, workflow reality

**Verify:**
- [ ] At least 1 Skeptic in the group
- [ ] Productive tension designed between at least 2 persona pairs
- [ ] Buying committee roles distributed across the group
- [ ] All personas at Level 3 activation

### Step 4: Save Output

If a simulation directory exists, save to `simulations/[name]/personas/persona-NN.md`.

Otherwise, present the persona cards to the user and offer to save to a specified location.

### Step 5: Quality Check

Run the richness check for each persona:
- [ ] Can you predict their reaction to a specific concept? (JTBD working)
- [ ] Do they have internal tensions? (Psychographic depth working)
- [ ] Are they grounded in market reality? (Trends working)
- [ ] Can you hear their voice? (Activation working)
- [ ] Do role expectations constrain their behavior? (Role Theory working)

Report any personas that fail the check and offer to enhance them.

## Skills Referenced
- `persona-building` — Full persona construction methodology

## Templates Referenced
- `TEMPLATE_persona-card.md`

## Output
- Individual persona cards (markdown files)
- Group composition summary with archetype distribution
