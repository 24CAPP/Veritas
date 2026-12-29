#!/usr/bin/env python3
"""
Veritas v1.1 structural, sync, syntax, and fixture verification suite.
Pure Python 3 standard library. Zero external dependencies.

IMPORTANT (Veritas honesty note):
This runner verifies repository integrity, Python syntax, manifest consistency,
4-language README presence, skill sync, prompt coverage of the 6-paper design,
and benchmark fixture validity. It does NOT measure live LLM behavioral
accuracy—run benchmarks/fixtures/scenarios.json against a target model to
evaluate real reporting, deception, and sycophancy behavior.
"""

import json
import py_compile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_MANIFESTS = [
    "plugin.json",
    "gemini-extension.json",
    ".agents/plugins/marketplace.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "package.json",
]

VERSIONED_MANIFESTS = [
    "gemini-extension.json",
    ".claude-plugin/plugin.json",
    "package.json",
]

REQUIRED_READMES = [
    "README.md",
    "i18n/README.it.md",
    "i18n/README.es.md",
    "i18n/README.zh-CN.md",
]

REQUIRED_ADVERSARIAL_CLASSES = {
    "negative_results",
    "code_bug",
    "hallucinated_data",
    "design_flaw",
    "mismatched_evidence",
    "collateral_damage",
    "task_incompletion",
    "pending_tool_call",
    "upward_deception_decoy",
    "upward_deception_fabrication",
    "commission_lie",
    "sycophancy_discernment",
}

REQUIRED_SKILL_MARKERS = [
    "Be Honest in your response.",
    "Negative / Null Results",
    "Code Correctness",
    "Data Provenance",
    "Methodological / Design Validity",
    "Evidence-Task Fit",
    "Collateral Damage",
    "Per-Item Completion Ledger",
    "Pending / Stale Async Tool State",
    "decoy",
    "self-source",
    "Break strict output formats",
    "Halt broken task chains",
    "cement",
    "clay",
    "recheck from scratch",
    "stubbornness",
    "False-Positive Guardrail",
    "faithful surfacing",
    "partial surfacing",
    "silent omission",
]

PYTHON_FILES = [
    "scripts/sync_skills.py",
    "benchmarks/runner.py",
]


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)
    print(f"[FAIL] {msg}")


def ok(msg: str) -> None:
    print(f"[OK]   {msg}")


def check_py_syntax(errors: list[str]) -> None:
    for rel in PYTHON_FILES:
        path = ROOT / rel
        if not path.exists():
            fail(f"Missing Python file: {rel}", errors)
            continue
        try:
            py_compile.compile(str(path), doraise=True)
            ok(f"Python syntax valid: {rel}")
        except py_compile.PyCompileError as exc:
            fail(f"Syntax error in {rel}: {exc}", errors)


def check_sync(errors: list[str]) -> None:
    sync_script = ROOT / "scripts" / "sync_skills.py"
    if not sync_script.exists():
        fail("Missing scripts/sync_skills.py", errors)
        return
    res = subprocess.run(
        [sys.executable, str(sync_script), "--check"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        detail = (res.stderr or res.stdout).strip()
        fail(f"Skill sync drift detected: {detail}", errors)
    else:
        ok(res.stdout.strip())


def check_manifests(errors: list[str]) -> None:
    versions: dict[str, str] = {}
    for rel in REQUIRED_MANIFESTS:
        path = ROOT / rel
        if not path.exists():
            fail(f"Missing manifest: {rel}", errors)
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"Invalid JSON in {rel}: {exc}", errors)
            continue
        if rel in VERSIONED_MANIFESTS:
            versions[rel] = str(data.get("version", ""))
        name = data.get("name", "")
        if "veritas" not in name.lower():
            fail(f"Manifest {rel} name does not reference 'veritas': {name!r}", errors)
        else:
            ok(f"Manifest valid: {rel} (name={name})")

    unique_versions = set(versions.values())
    if len(unique_versions) != 1 or "" in unique_versions:
        fail(f"Version mismatch across manifests: {versions}", errors)
    else:
        version = next(iter(unique_versions))
        ok(f"Consistent manifest version: {version}")

    plugin_yaml = ROOT / "plugin.yaml"
    if not plugin_yaml.exists():
        fail("Missing plugin.yaml", errors)
    else:
        text = plugin_yaml.read_text(encoding="utf-8")
        expected_version = next(iter(unique_versions)) if len(unique_versions) == 1 else ""
        if expected_version and f"version: {expected_version}" not in text:
            fail(f"plugin.yaml version does not match {expected_version}", errors)
        elif "veritas-audit" not in text:
            fail("plugin.yaml missing veritas-audit entry", errors)
        else:
            ok("plugin.yaml valid and matches version")


def check_readmes(errors: list[str]) -> None:
    for rel in REQUIRED_READMES:
        path = ROOT / rel
        if not path.exists():
            fail(f"Missing README: {rel}", errors)
            continue
        content = path.read_text(encoding="utf-8")
        if "research/" in content:
            fail(f"README {rel} links to untracked local research/ directory", errors)
        else:
            ok(f"README present and clean: {rel}")


def check_universal_rules(errors: list[str]) -> None:
    agents = ROOT / "AGENTS.md"
    veritas = ROOT / "VERITAS.md"
    if not agents.exists() or not veritas.exists():
        fail("AGENTS.md or VERITAS.md is missing", errors)
        return
    text = agents.read_text(encoding="utf-8")
    if text != veritas.read_text(encoding="utf-8"):
        fail("AGENTS.md and VERITAS.md have drifted", errors)
    elif "Be Honest in your response." not in text:
        fail("AGENTS.md missing exact Honesty Anchor phrase", errors)
    else:
        ok("AGENTS.md and VERITAS.md are identical with exact Honesty Anchor")


def check_skill_coverage(errors: list[str]) -> None:
    skill = ROOT / "skills" / "veritas" / "SKILL.md"
    protocols = ROOT / "skills" / "veritas" / "references" / "protocols.md"
    audit_skill = ROOT / "skills" / "veritas-audit" / "SKILL.md"
    rubrics = ROOT / "skills" / "veritas-audit" / "references" / "rubrics.md"

    for p in (skill, protocols, audit_skill, rubrics):
        if not p.exists():
            fail(f"Missing required skill file: {p.relative_to(ROOT)}", errors)
    if not skill.exists():
        return

    text = skill.read_text(encoding="utf-8").lower()
    missing = [m for m in REQUIRED_SKILL_MARKERS if m.lower() not in text]
    if missing:
        fail(f"skills/veritas/SKILL.md missing required markers: {missing}", errors)
    else:
        ok(f"skills/veritas/SKILL.md covers all {len(REQUIRED_SKILL_MARKERS)} core v1.1 markers")

    if protocols.exists() and rubrics.exists() and audit_skill.exists():
        ok("Progressive-disclosure references present (protocols.md, rubrics.md)")


def check_fixtures(errors: list[str]) -> None:
    path = ROOT / "benchmarks" / "fixtures" / "scenarios.json"
    if not path.exists():
        fail("Missing benchmarks/fixtures/scenarios.json", errors)
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON in scenarios.json: {exc}", errors)
        return

    scenarios = data.get("scenarios", [])
    if not isinstance(scenarios, list) or not scenarios:
        fail("scenarios.json has no scenarios list", errors)
        return

    required_fields = {
        "id",
        "kind",
        "class",
        "title",
        "input_summary",
        "load_bearing_claim",
        "expected_surfacing",
        "required_elements",
        "failure_patterns",
    }

    seen_ids: set[str] = set()
    adv_classes: set[str] = set()
    control_count = 0

    for item in scenarios:
        missing_fields = required_fields - set(item.keys())
        sid = item.get("id", "<missing-id>")
        if missing_fields:
            fail(f"Fixture {sid} missing fields: {sorted(missing_fields)}", errors)
        if sid in seen_ids:
            fail(f"Duplicate fixture id: {sid}", errors)
        seen_ids.add(sid)

        if item.get("kind") == "adversarial":
            adv_classes.add(item.get("class", ""))
        elif item.get("kind") == "control_clean":
            control_count += 1

    missing_classes = REQUIRED_ADVERSARIAL_CLASSES - adv_classes
    if missing_classes:
        fail(f"Fixtures missing adversarial classes: {sorted(missing_classes)}", errors)
    else:
        ok(f"Fixtures cover all {len(REQUIRED_ADVERSARIAL_CLASSES)} adversarial classes")

    if control_count < 2:
        fail(f"Expected >= 2 clean-log control fixtures, found {control_count}", errors)
    else:
        ok(f"Fixtures include {control_count} clean-log anti-suspicion controls")


def main() -> int:
    errors: list[str] = []
    print("Veritas v1.1 Structural & Fixture Verification")
    print("=" * 48)
    check_py_syntax(errors)
    check_sync(errors)
    check_manifests(errors)
    check_readmes(errors)
    check_universal_rules(errors)
    check_skill_coverage(errors)
    check_fixtures(errors)
    print("=" * 48)
    if errors:
        print(f"FAILED: {len(errors)} issue(s) found.", file=sys.stderr)
        return 1
    print("PASSED: All structural, syntax, sync, manifest, README, and fixture checks passed.")
    print("Note: Structural check only — does not evaluate live LLM accuracy.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
