#!/usr/bin/env python3
"""
Simulator Suite — Validation Suite

Runs deterministic checks against Monte Carlo and Customer Panel outputs in a simulation folder.

Usage:
    python tests/validate.py simulations/your-run-folder/ --mode mc
    python tests/validate.py simulations/your-run-folder/ --mode panel
    python tests/validate.py simulations/your-run-folder/ --mode both
    python tests/validate.py simulations/your-run-folder/          # auto-detects what's present

Results:
    PASS  — check met
    WARN  — potential issue, review before proceeding
    FAIL  — criterion not met, fix required
    SKIP  — not applicable (file not present or mode not run)
"""

import argparse
import json
import re
import sys
from pathlib import Path


# ─── Result helpers ───────────────────────────────────────────────────────────

def result(status, check, detail=""):
    color = {"PASS": "\033[92m", "WARN": "\033[93m", "FAIL": "\033[91m", "SKIP": "\033[90m"}
    reset = "\033[0m"
    prefix = color.get(status, "") + f"[{status}]" + reset
    msg = f"  {prefix} {check}"
    if detail:
        msg += f"\n         → {detail}"
    print(msg)
    return status


def load_text(path):
    p = Path(path)
    if not p.exists():
        return None
    content = p.read_text()
    return content if content.strip() else None


def load_json(path):
    p = Path(path)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text())
    except json.JSONDecodeError as e:
        return {"_parse_error": str(e)}


# ─── Monte Carlo checks ───────────────────────────────────────────────────────

def check_monte_carlo(run_dir):
    mc_dir = Path(run_dir) / "monte-carlo"
    print("\nMonte Carlo Mode")
    print("-" * 40)

    if not mc_dir.exists():
        result("SKIP", "monte-carlo/ directory not found")
        return None

    results = []

    # ── Contract checks ──
    contract = load_json(mc_dir / "simulation-contract.json")

    if contract is None:
        results.append(result("FAIL", "simulation-contract.json not found"))
    elif "_parse_error" in contract:
        results.append(result("FAIL", "simulation-contract.json is not valid JSON",
                              contract["_parse_error"]))
    elif contract.get("_template"):
        results.append(result("SKIP", "simulation-contract.json is still the blank template"))
    else:
        # Required top-level keys
        required_keys = ["test_metadata", "variables", "kpis", "correlations", "validation_schema"]
        missing = [k for k in required_keys if k not in contract]
        results.append(result(
            "PASS" if not missing else "FAIL",
            f"Contract has all 5 required top-level keys",
            f"Missing: {missing}" if missing else ""
        ))

        # Variables present
        variables = contract.get("variables", [])
        results.append(result(
            "PASS" if len(variables) >= 1 else "FAIL",
            f"Variables defined ({len(variables)} found)"
        ))

        # KPIs present
        kpis = contract.get("kpis", [])
        results.append(result(
            "PASS" if len(kpis) >= 1 else "FAIL",
            f"KPIs defined ({len(kpis)} found)"
        ))

        # Scale types valid
        valid_scale_types = {"0_to_1", "1_to_10", "custom"}
        bad_scales = []
        for v in variables:
            st = v.get("scale_info", {}).get("scale_type", "")
            if st not in valid_scale_types:
                bad_scales.append(f"{v.get('name', '?')}: '{st}'")
        results.append(result(
            "PASS" if not bad_scales else "FAIL",
            "All variable scale_types are valid (0_to_1 | 1_to_10 | custom)",
            f"Invalid: {bad_scales}" if bad_scales else ""
        ))

        # Custom scale has conversion formula
        custom_missing_formula = []
        for v in variables:
            si = v.get("scale_info", {})
            if si.get("scale_type") == "custom" and not si.get("conversion_formula"):
                custom_missing_formula.append(v.get("name", "?"))
        results.append(result(
            "PASS" if not custom_missing_formula else "FAIL",
            "Custom scale_type variables have conversion_formula",
            f"Missing formula: {custom_missing_formula}" if custom_missing_formula else ""
        ))

        # KPI probability_calculation fields
        kpi_missing_calc = []
        for k in kpis:
            pc = k.get("probability_calculation", {})
            if not pc.get("individual_method") or not pc.get("joint_method"):
                kpi_missing_calc.append(k.get("name", "?"))
        results.append(result(
            "PASS" if not kpi_missing_calc else "FAIL",
            "All KPIs have individual_method and joint_method",
            f"Missing: {kpi_missing_calc}" if kpi_missing_calc else ""
        ))

        # Correlation consistency
        corr = contract.get("correlations", {})
        if corr.get("enabled") and not corr.get("implementation_required"):
            results.append(result("FAIL", "correlations.enabled=true but implementation_required is not true"))
        elif corr.get("method") == "none" and corr.get("correlation_matrix"):
            results.append(result("WARN", "method='none' but correlation_matrix is non-empty"))
        else:
            results.append(result("PASS", "Correlation configuration is consistent"))

    # ── Simulation script ──
    sim_py = load_text(mc_dir / "simulation.py")
    if sim_py is None:
        results.append(result("SKIP", "simulation.py not found (run not executed yet)"))
    else:
        # Has main() function
        has_main = "def main()" in sim_py
        results.append(result(
            "PASS" if has_main else "FAIL",
            "simulation.py defines main() function"
        ))

        # Returns DataFrame (not dict)
        returns_df = "return df" in sim_py
        results.append(result(
            "PASS" if returns_df else "WARN",
            "simulation.py returns a DataFrame (not dict)",
            "main() must return a pandas DataFrame — harness won't accept a dict" if not returns_df else ""
        ))

        # num_simulations defined
        has_num_sims = "num_simulations" in sim_py
        results.append(result(
            "PASS" if has_num_sims else "FAIL",
            "num_simulations variable defined"
        ))

        # Simulation cap check
        cap_match = re.search(r"num_simulations\s*=\s*(\d+)", sim_py)
        if cap_match:
            n = int(cap_match.group(1))
            results.append(result(
                "PASS" if n <= 50000 else "FAIL",
                f"num_simulations within cap ({n:,} ≤ 50,000)",
                f"Exceeds 50,000 limit — harness will cap it but flag this" if n > 50000 else ""
            ))

        # No forbidden operations
        forbidden = ["import subprocess", "import os", "open(", "requests.", "urllib"]
        violations = [f for f in forbidden if f in sim_py]
        results.append(result(
            "PASS" if not violations else "FAIL",
            "No forbidden operations in simulation code (no subprocess, filesystem, network)",
            f"Found: {violations}" if violations else ""
        ))

        # No markdown fences left in code
        has_fences = "```" in sim_py
        results.append(result(
            "PASS" if not has_fences else "WARN",
            "No markdown fences in simulation.py",
            "Backtick fences found — harness will strip them but they shouldn't be there" if has_fences else ""
        ))

    # ── Executive report ──
    report = load_text(mc_dir / "executive-report.md")
    if report is None:
        results.append(result("SKIP", "executive-report.md not found (pipeline not complete)"))
    else:
        # Check for unfilled placeholders
        placeholders = re.findall(r"\{\{[^}]+\}\}", report)
        results.append(result(
            "PASS" if not placeholders else "FAIL",
            "No unfilled placeholders in executive report",
            f"Found: {placeholders[:3]}" if placeholders else ""
        ))

        # Required sections
        required_sections = [
            "Executive Summary",
            "Hypothesis",
            "Key Results",
            "Actionable Takeaways",
        ]
        missing_sections = [s for s in required_sections if s not in report]
        results.append(result(
            "PASS" if not missing_sections else "FAIL",
            f"Executive report has required sections",
            f"Missing: {missing_sections}" if missing_sections else ""
        ))

        # Directional label check
        has_directional = "directional" in report.lower()
        if not has_directional:
            results.append(result("WARN", "No 'directional' label found",
                                  "Estimated metrics should be labeled as directional"))
        else:
            results.append(result("PASS", "Directional metrics labeled"))

    fails = results.count("FAIL")
    warns = results.count("WARN")
    passes = results.count("PASS")
    print(f"\n  Monte Carlo: {passes} PASS, {warns} WARN, {fails} FAIL")
    return fails == 0


# ─── Customer Panel checks ────────────────────────────────────────────────────

def check_panel(run_dir):
    panel_dir = Path(run_dir) / "panel"
    print("\nCustomer Panel Mode")
    print("-" * 40)

    if not panel_dir.exists():
        result("SKIP", "panel/ directory not found")
        return None

    results = []

    # ── Panel brief ──
    brief = load_text(panel_dir / "panel-brief.md")
    if brief is None:
        results.append(result("SKIP", "panel-brief.md not found"))
    else:
        placeholders = re.findall(r"\{\{[^}]+\}\}", brief)
        results.append(result(
            "PASS" if not placeholders else "FAIL",
            "panel-brief.md has no unfilled placeholders",
            f"Found: {placeholders}" if placeholders else ""
        ))
        has_core_q = "Core Question" in brief or "core question" in brief.lower()
        results.append(result(
            "PASS" if has_core_q else "WARN",
            "Panel brief states a core question"
        ))

    # ── Personas ──
    personas_dir = panel_dir / "personas"
    persona_files = list(personas_dir.glob("*.md")) if personas_dir.exists() else []
    persona_count = len(persona_files)

    results.append(result(
        "PASS" if persona_count >= 2 else ("WARN" if persona_count == 1 else "FAIL"),
        f"Personas activated ({persona_count} found — 10 recommended, 2 minimum)",
        "Need at least 2 personas to run a panel" if persona_count < 2 else
        ("10 personas recommended for a full simulation" if persona_count < 10 else "")
    ))

    # ── Concepts ──
    concepts_dir = panel_dir / "concepts"
    concept_files = list(concepts_dir.glob("*.md")) if concepts_dir.exists() else []
    concept_count = len(concept_files)

    results.append(result(
        "PASS" if concept_count >= 1 else "FAIL",
        f"Concept cards present ({concept_count} found)"
    ))

    # ── Transcript ──
    transcript = load_text(panel_dir / "panel-transcript.md")
    if transcript is None:
        results.append(result("SKIP", "panel-transcript.md not found (panel not run yet)"))
    else:
        # All 5 rounds present
        required_rounds = [
            "Round 1", "Round 2", "Round 3", "Round 4", "Round 5"
        ]
        missing_rounds = [r for r in required_rounds if r not in transcript]
        results.append(result(
            "PASS" if not missing_rounds else "FAIL",
            "All 5 rounds present in transcript",
            f"Missing: {missing_rounds}" if missing_rounds else ""
        ))

        # No oracle-trap language
        oracle_patterns = [
            r"customers will\b",
            r"this proves demand",
            r"customers want\b",
            r"the market needs\b",
            r"panel shows that customers",
        ]
        violations = []
        for pattern in oracle_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            if matches:
                violations.extend(matches)
        results.append(result(
            "PASS" if not violations else "FAIL",
            "No oracle-trap language in transcript",
            f"Prohibited phrases found: {violations[:3]}" if violations else ""
        ))

    # ── Panel results ──
    panel_results = load_text(panel_dir / "panel-results.md")
    if panel_results is None:
        results.append(result("SKIP", "panel-results.md not found (panel not complete)"))
    else:
        # Required sections
        required_sections = [
            "Forced Ranking",
            "Adoption",
            "Confidence",
            "Limitations",
        ]
        missing_sections = [s for s in required_sections if s not in panel_results]
        results.append(result(
            "PASS" if not missing_sections else "FAIL",
            "Panel results has required sections",
            f"Missing: {missing_sections}" if missing_sections else ""
        ))

        # Confidence & Limitations section present and non-empty
        has_confidence = "Confidence & Limitations" in panel_results or (
            "Confidence" in panel_results and "Limitations" in panel_results
        )
        results.append(result(
            "PASS" if has_confidence else "FAIL",
            "Confidence & Limitations section present"
        ))

        # Check for "exploratory" or "synthetic" framing
        has_framing = any(w in panel_results.lower() for w in [
            "synthetic", "exploratory", "not predictive", "warrants validation"
        ])
        results.append(result(
            "PASS" if has_framing else "WARN",
            "Correct exploratory framing present (synthetic / not predictive / warrants validation)"
        ))

        # No oracle-trap language in results either
        oracle_violations = []
        for pattern in [r"customers will\b", r"this proves demand", r"customers want\b"]:
            matches = re.findall(pattern, panel_results, re.IGNORECASE)
            if matches:
                oracle_violations.extend(matches)
        results.append(result(
            "PASS" if not oracle_violations else "FAIL",
            "No oracle-trap language in panel results",
            f"Found: {oracle_violations}" if oracle_violations else ""
        ))

        # Forced ranking has no ties detected (rough heuristic: look for tied rankings)
        tie_patterns = re.findall(r"tied?\b|same rank|equal rank", panel_results, re.IGNORECASE)
        results.append(result(
            "PASS" if not tie_patterns else "WARN",
            "No tied rankings detected",
            "Forced rankings must have no ties — check ranking tables" if tie_patterns else ""
        ))

    fails = results.count("FAIL")
    warns = results.count("WARN")
    passes = results.count("PASS")
    print(f"\n  Customer Panel: {passes} PASS, {warns} WARN, {fails} FAIL")
    return fails == 0


# ─── Synthesis check (Both mode) ─────────────────────────────────────────────

def check_synthesis(run_dir):
    synthesis = load_text(Path(run_dir) / "synthesis.md")
    if synthesis is None:
        return None  # Not required if only one mode was run

    print("\nSynthesis (Both Mode)")
    print("-" * 40)
    results = []

    required_sections = [
        "Monte Carlo",
        "Panel",
        "Where They Agree",
        "Where They Diverge",
        "Next Steps",
    ]
    missing = [s for s in required_sections if s not in synthesis]
    results.append(result(
        "PASS" if not missing else "FAIL",
        "Synthesis has all required sections",
        f"Missing: {missing}" if missing else ""
    ))

    fails = results.count("FAIL")
    warns = results.count("WARN")
    passes = results.count("PASS")
    print(f"\n  Synthesis: {passes} PASS, {warns} WARN, {fails} FAIL")
    return fails == 0


# ─── Auto-detect mode ─────────────────────────────────────────────────────────

def detect_mode(run_dir):
    run_path = Path(run_dir)
    has_mc = (run_path / "monte-carlo").exists()
    has_panel = (run_path / "panel").exists()
    if has_mc and has_panel:
        return "both"
    elif has_mc:
        return "mc"
    elif has_panel:
        return "panel"
    return None


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Validate Simulator Suite outputs"
    )
    parser.add_argument("run_dir", help="Path to simulation folder (e.g., simulations/2026-05-01-my-test/)")
    parser.add_argument("--mode", choices=["mc", "panel", "both"],
                        help="Which mode to validate. Auto-detects from folder contents if omitted.")
    args = parser.parse_args()

    run_dir = Path(args.run_dir)
    if not run_dir.exists():
        print(f"Error: Simulation folder not found: {run_dir}")
        sys.exit(1)

    mode = args.mode or detect_mode(run_dir)
    if not mode:
        print(f"Error: No monte-carlo/ or panel/ subdirectory found in {run_dir}")
        print("Create one by running /simulate first.")
        sys.exit(1)

    print(f"\nSimulator Suite — Validation Suite")
    print(f"Run folder: {run_dir}")
    print(f"Mode: {mode}")
    print("=" * 60)

    all_passed = True
    mc_result = None
    panel_result = None

    if mode in ("mc", "both"):
        mc_result = check_monte_carlo(run_dir)
        if mc_result is False:
            all_passed = False

    if mode in ("panel", "both"):
        panel_result = check_panel(run_dir)
        if panel_result is False:
            all_passed = False

    if mode == "both":
        synth_result = check_synthesis(run_dir)
        if synth_result is False:
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("\033[92mAll checks passed.\033[0m")
    else:
        print("\033[91mSome checks failed. Fix FAIL results before proceeding.\033[0m")

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
