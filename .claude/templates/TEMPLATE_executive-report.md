# Monte Carlo Simulation — Executive Report

## Executive Summary

[~150 words: State the purpose of the simulation, the key finding, and why it matters to leadership. Lead with the verdict.]

---

## Hypothesis

[Restate the user's research question in plain language. Explain why this question matters in the business context. Include the specific threshold or target being tested.]

---

## Methodology Overview

[Brief, accessible explanation of the simulation setup:]
- **Variables modeled:** [Count and brief list]
- **Iterations:** [Number of simulations run]
- **Correlations:** [Whether inter-variable correlations were modeled and method used]
- **Key assumptions:** [2-3 most important assumptions from the contract]

---

## Key Results

### KPI Performance Table

| KPI | Mean | Median | P5 (Downside) | P95 (Upside) | P(Above Threshold) | Target |
|-----|------|--------|---------------|---------------|---------------------|--------|
| [KPI 1] | [value] | [value] | [value] | [value] | [probability] | [target] |
| [KPI 2] | [value] | [value] | [value] | [value] | [probability] | [target] |

### Joint Probability

[Probability that ALL KPIs simultaneously exceed their thresholds. Explain what this means in business terms.]

### Sensitivity Analysis (Top Drivers)

| Rank | Input Variable | Most Affected KPI | Correlation | Interpretation |
|------|---------------|-------------------|-------------|----------------|
| 1 | [variable] | [KPI] | [r value] | [What this means] |
| 2 | [variable] | [KPI] | [r value] | [What this means] |
| 3 | [variable] | [KPI] | [r value] | [What this means] |

### Tail Risk

[Describe the 5th percentile scenario — what does the downside look like? Is it acceptable?]

---

## Validation Overview

[Summarize model strengths and weaknesses:]
- **Schema compliance:** [Pass/fail and any notes]
- **Distribution fitness:** [Were chosen distributions appropriate?]
- **Correlation implementation:** [Was the copula correctly applied?]
- **Limitations:** [What the model cannot capture — market shocks, regulatory changes, etc.]

---

## Actionable Takeaways

1. **[Insight]** — [Recommendation based on results]
2. **[Insight]** — [Recommendation based on results]
3. **[Insight]** — [Recommendation based on results]
4. **[Insight]** — [Recommendation based on results] *(optional)*
5. **[Insight]** — [Recommendation based on results] *(optional)*

---

## Appendix

### Simulation Parameters
- **Iterations:** [N]
- **Variables:** [Count]
- **KPIs:** [Count]
- **Correlation method:** [gaussian_copula / none]

### Variable Distributions Used
| Variable | Distribution | Parameters |
|----------|-------------|------------|
| [var] | [dist] | [params] |

### Full Contract Reference
[Link or note that the contract JSON is available on request]
