# Simulation Contract JSON Schema Reference

Use this as a reference when generating the Simulation Contract in Step 1 of the Monte Carlo Simulator pipeline.

## Full Schema

```json
{
  "test_metadata": {
    "objective": "What the simulation aims to determine",
    "methodology": "Monte Carlo simulation with N iterations",
    "business_context": "The business scenario being tested",
    "assumptions": [
      "Key assumption 1",
      "Key assumption 2"
    ]
  },
  "variables": [
    {
      "name": "variable_name_snake_case",
      "description": "What this variable represents",
      "data_type": "continuous | discrete | categorical | binary",
      "scale_info": {
        "scale_type": "0_to_1 | 1_to_10 | custom",
        "min_value": 0,
        "max_value": 1,
        "units": "proportion | rating | dollars | count | etc.",
        "direction": "higher_better | lower_better | neutral",
        "conversion_formula": "Only required if scale_type is custom"
      },
      "constraints": {
        "required": true,
        "validation_rules": [
          "value >= 0",
          "value <= 1"
        ]
      }
    }
  ],
  "kpis": [
    {
      "name": "kpi_name_snake_case",
      "description": "What this KPI measures",
      "calculation_method": "Formula or description of how to compute from variables",
      "target_probability": 0.7,
      "threshold_value": 100000,
      "probability_calculation": {
        "individual_method": "P(kpi > threshold) from simulation samples",
        "joint_method": "P(all KPIs > their thresholds simultaneously)"
      }
    }
  ],
  "correlations": {
    "enabled": true,
    "method": "gaussian_copula | none",
    "correlation_matrix": [
      {
        "variable_1": "var_a",
        "variable_2": "var_b",
        "correlation_coefficient": 0.6
      }
    ],
    "implementation_required": true
  },
  "validation_schema": {
    "strict_validation": true,
    "error_on_schema_violation": true,
    "required_outputs": [
      "kpi_name_1",
      "kpi_name_2"
    ]
  }
}
```

## Field Notes

### data_type
- `continuous`: Real-valued (rates, dollars, scores)
- `discrete`: Integer-valued (counts, quantities)
- `categorical`: Named categories (segments, types)
- `binary`: 0 or 1 only

### scale_type
- `0_to_1`: Use for proportions, probabilities, rates, and binary variables
- `1_to_10`: Use for rating scales
- `custom`: Only when a non-standard conversion is needed — must include `conversion_formula`

### correlation_coefficient
- Range: -1.0 to 1.0
- 0.0 = independent
- Positive = variables move together
- Negative = variables move inversely

### target_probability
- The probability the stakeholder hopes/expects (e.g., 0.7 = "70% chance of exceeding threshold")
- Used in the report to compare against simulated probability
