---
name: Monte Carlo Simulator
version: "1.0"
triggers:
  - monte carlo
  - simulation
  - hypothesis test
  - simulate
dependencies:
  python: ["numpy", "scipy", "pandas"]
---

# Monte Carlo Simulator

Run Monte Carlo simulations to stress-test innovation hypotheses. Translates a business idea + research question into a statistically rigorous simulation with an executive-ready report.

## Pipeline (7 Steps)

Execute these steps in order. Steps 1-4 and 6-7 are your reasoning. Step 5 is Python execution via `harness.py`.

---

### Step 1: Generate Simulation Contract JSON

Produce a JSON object that defines the complete test specification. This is the single source of truth for the simulation.

**Required top-level keys:**

```json
{
  "test_metadata": {
    "objective": "string",
    "methodology": "string",
    "business_context": "string",
    "assumptions": ["string"]
  },
  "variables": [
    {
      "name": "string (snake_case)",
      "description": "string",
      "data_type": "continuous | discrete | categorical | binary",
      "scale_info": {
        "scale_type": "0_to_1 | 1_to_10 | custom",
        "min_value": 0,
        "max_value": 1,
        "units": "string",
        "direction": "higher_better | lower_better | neutral",
        "conversion_formula": "string (required if custom)"
      },
      "constraints": {
        "required": true,
        "validation_rules": ["string"]
      }
    }
  ],
  "kpis": [
    {
      "name": "string (snake_case, must match DataFrame column name exactly)",
      "description": "string",
      "calculation_method": "string (formula or description)",
      "target_probability": 0.0,
      "threshold_value": 0,
      "probability_calculation": {
        "individual_method": "string",
        "joint_method": "string"
      }
    }
  ],
  "correlations": {
    "enabled": true,
    "method": "gaussian_copula | none",
    "correlation_matrix": [
      {
        "variable_1": "string",
        "variable_2": "string",
        "correlation_coefficient": 0.0
      }
    ],
    "implementation_required": true
  },
  "validation_schema": {
    "strict_validation": true,
    "error_on_schema_violation": true,
    "required_outputs": ["string"]
  }
}
```

**Scale type rules:**
- Binary (0/1): use `0_to_1`
- Percentage/probability: use `0_to_1`
- Rating scale: use `1_to_10`
- Only use `custom` when a specific conversion formula is needed

**Inputs needed:** business_idea, research_question, context_input

---

### Step 2: Validate Contract

Check the contract JSON for structural correctness before proceeding.

**Validation checklist:**
1. All 5 required top-level keys present: `test_metadata`, `variables`, `kpis`, `correlations`, `validation_schema`
2. If `correlations.enabled` is true, then `implementation_required` must also be true
3. If `correlations.method` is `"none"`, correlation_matrix must be empty
4. Every variable has a valid `scale_type` (`0_to_1`, `1_to_10`, or `custom`)
5. If `scale_type` is `custom`, a `conversion_formula` must be provided
6. Every KPI has both `individual_method` and `joint_method` in its `probability_calculation`

If validation fails, fix the issues inline and note what was corrected. Do not proceed with an invalid contract.

---

### Step 3: Estimate Distributions

For each variable in the contract, recommend a probability distribution with parameters.

**Distribution selection guide:**

| Variable Type | Recommended Distribution | When to Use |
|---|---|---|
| 0-1 bounded (rates, proportions) | Beta(alpha, beta) | Most common for business rates |
| Continuous unbounded | Normal(mu, sigma) | Symmetric uncertainty |
| Continuous with hard bounds | Triangular(min, mode, max) | When you have min/likely/max estimates |
| Count data | Poisson(lambda) | Event counts per period |
| Time-to-event | Exponential(lambda) | Waiting times |
| Right-skewed positive | Lognormal(mu, sigma) | Revenue, costs, durations |
| Equal probability range | Uniform(low, high) | Maximum uncertainty within bounds |

**Parameter estimation from context:**
- Look for explicit numbers in the context ("expect 60% adoption" -> Beta with mean ~0.6)
- Use industry benchmarks when mentioned
- Set variance based on confidence level (high confidence = low variance)
- For Beta distribution: if you want mean=m and variance is moderate, use alpha=m*k, beta=(1-m)*k where k controls concentration (higher k = tighter)

**Correlation implementation:**
If correlations are enabled, specify which variables are correlated and confirm Gaussian copula will be used. The code generator will implement this using `multivariate_normal` + inverse CDF transform.

---

### Step 4: Generate Python Simulation Code

Generate a standalone Python script that the harness will execute.

**Mandatory code structure:**

```python
import numpy as np
import pandas as pd
from scipy.stats import norm, beta, triang, uniform, multivariate_normal

def apply_correlations(correlation_matrix, num_simulations):
    """Gaussian copula for correlated variables."""
    n_vars = len(correlation_matrix)
    mean = np.zeros(n_vars)
    correlated_normals = multivariate_normal.rvs(
        mean=mean, cov=correlation_matrix, size=num_simulations
    )
    correlated_uniforms = norm.cdf(correlated_normals)
    return correlated_uniforms

def main():
    num_simulations = 10000

    # 1. Define correlation matrix (if correlations enabled)
    # 2. Generate correlated uniform samples
    # 3. Transform to target distributions via inverse CDF (ppf)
    # 4. Generate independent variables separately
    # 5. Build DataFrame with ALL variables
    # 6. Calculate KPIs and add to DataFrame
    # 7. Return the DataFrame

    return df
```

**Critical rules:**
1. `num_simulations` must be defined first (max 50,000)
2. Use `size=num_simulations` in all random generation
3. KPI column names MUST match contract exactly (snake_case)
4. Return a pandas DataFrame — the harness handles all statistics
5. Do NOT compute joint probability, sensitivity, or descriptive stats — the harness does this
6. Do NOT include markdown fences — output raw Python only
7. Use `ppf()` (inverse CDF) to transform correlated uniforms to target distributions
8. For 1-10 scale variables: `1 + 9 * beta.ppf(uniform_sample, a, b)`

---

### Step 5: Execute Simulation

Write the generated code to a temp file and run it through the harness.

**Execution sequence:**
1. Write code to `/tmp/mc_sim_TIMESTAMP.py`
2. Run: `python3 PATH_TO_HARNESS/harness.py /tmp/mc_sim_TIMESTAMP.py`
3. Capture JSON output from stdout
4. Check `status` field — if `"error"`, attempt fix (max 2 retries)

**Harness output structure:**
```json
{
  "status": "success",
  "kpi_probabilities": {
    "kpi_name": {
      "individual_probability": 0.5,
      "joint_probability": 0.25,
      "threshold_analysis": { "threshold_value": 100, "probability_above_threshold": 0.5 },
      "descriptive_statistics": { "mean": 100, "std": 20, "percentile_5": 65, "percentile_95": 135, ... }
    }
  },
  "variable_statistics": { ... },
  "sensitivity_analysis": { "kpi_name": { "var_name": { "correlation": 0.8, "impact_rank": 1 } } },
  "schema_validation": { "compliant": true, "num_simulations": 10000 },
  "execution_logs": [ ... ]
}
```

**On error:** Read the error message and traceback from `execution_logs`. Fix the generated code (common issues: wrong column names, missing imports, array shape mismatches). Retry up to 2 times.

---

### Step 6: Analyze Results

With the harness JSON output and the contract, produce a validation report covering:

1. **Schema compliance** — Do results match contract requirements?
2. **KPI probability analysis** — Individual and joint probabilities vs targets
3. **Sensitivity analysis** — Which input variables drive which KPIs most?
4. **Scale/unit validation** — Are results in the correct scales?
5. **Correlation assessment** — Did copula implementation affect outcomes?
6. **Risk assessment** — Tail risk (5th percentile), upside (95th percentile)
7. **Validation warnings** — Any schema violations or anomalies

---

### Step 7: Write Executive Report

Using the template at `TEMPLATE_executive-report.md`, produce a report with these sections:

1. **Executive Summary** (~150 words) — Purpose, key finding, strategic implication
2. **Hypothesis** — Plain language restatement with business context
3. **Methodology Overview** — Variables, iterations, assumptions (accessible language)
4. **Key Results** — KPI table, joint probability, sensitivity rankings, tail risk
5. **Validation Overview** — Model strengths/weaknesses affecting credibility
6. **Actionable Takeaways** — 3-5 strategic insights for decision-makers

**Tone:** Neutral, evidence-based. No hype. Technical detail in context, not jargon.

---

## Anti-Patterns

- Generating statistics in the simulation code (the harness does this)
- Returning a dict instead of a DataFrame from main()
- Using `len(variables)` instead of `num_simulations` for sample size
- Ignoring correlations declared in the contract
- Using `"custom"` scale_type for binary variables (use `"0_to_1"`)
- Including markdown fences in generated Python code
- Exceeding 50,000 iterations

## Quick Reference

| Item | Value |
|---|---|
| Max simulations | 50,000 |
| Max retries on error | 2 |
| Required return type | pandas DataFrame |
| Correlation method | Gaussian copula |
| Harness location | `.claude/skills/monte-carlo-simulator/harness.py` |
| Contract template | `.claude/templates/TEMPLATE_simulation-contract.md` |
| Report template | `.claude/templates/TEMPLATE_executive-report.md` |
