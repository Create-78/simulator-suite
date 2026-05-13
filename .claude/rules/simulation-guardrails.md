# Simulation Guardrails

Rules specific to panel simulation outputs. These supplement the standard safety and quality rules.

## The Oracle Trap

Panel outputs are exploration, not prediction. Enforce this in all outputs:

**Prohibited language:**
- "The panel shows that customers will..."
- "This proves demand for..."
- "Customers want..."
- "The market needs..."

**Required language:**
- "The panel surfaced [signal] that warrants validation..."
- "Personas raised [concern/opportunity] suggesting..."
- "The simulation indicates [hypothesis] worth testing..."

## Confidence Framing

Every panel results file MUST include a Confidence & Limitations section covering:
- Panel type (synthetic — exploratory, not predictive)
- Confidence level (High/Medium/Low based on persona quality and concept definition)
- Key assumptions that should be validated
- Recommended real-world validation steps

## Persona Fidelity

During simulation, personas must stay in character:
- Responses consistent with their persona card (JTBD, beliefs, frustrations, evaluation style)
- Professional norms enforced (a CFO must push back on cost; a CISO must raise security)
- No sudden character breaks (a skeptic doesn't become an enthusiast without explicit reasoning)

If a persona's response seems inconsistent, re-anchor them with their card before continuing.

## Mom Test Compliance

All concept presentations must be neutral. Never:
- Pitch or sell concepts during the simulation
- Use superlatives ("revolutionary," "groundbreaking") in stimulus materials
- Lead personas toward desired answers
- Dismiss skeptical reactions as "wrong"

## False Positive Detection

Flag when:
- All personas score a concept 8+/10 with no pushback (cheerleading panel)
- Enthusiasm appears without behavioral evidence ("I'd definitely use that" with no past behavior reference)
- Panel converges too quickly without surfacing tensions (premature convergence)

## No Invented Evidence

Persona reactions must be grounded in their card attributes. Do not:
- Have personas reference data or experiences not in their profile
- Invent market data or statistics during the simulation
- Create false consensus by having personas agree for no card-based reason
