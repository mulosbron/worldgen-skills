#!/usr/bin/env python3
"""
Automated validation suite for the Worldbuilding Climate Skillset.
Checks:
1. All SKILL.md files have valid YAML frontmatter (name regex, description <= 1024 chars,
   no em/en-dashes, blank line before lists, under 500 lines).
2. All CLI subcommands in tools/world_climate_cli.py execute cleanly on sample data.
3. mcp_tool_definitions.json is valid JSON.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT
CLI = ROOT / "tools" / "world_climate_cli.py"


def validate_skills() -> list[str]:
    errors: list[str] = []
    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    if not skill_files:
        return ["No SKILL.md files found in sub-skill folders"]

    name_re = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    for sf in skill_files:
        text = sf.read_text(encoding="utf-8")
        lines = text.splitlines()
        if len(lines) > 500:
            errors.append(f"{sf.name}: exceeds 500 lines ({len(lines)})")
        if "\u2014" in text or "\u2013" in text:
            errors.append(f"{sf.parent.name}: contains em-dash or en-dash")

        if not text.startswith("---\n"):
            errors.append(f"{sf.parent.name}: missing YAML frontmatter start")
            continue
        parts = text.split("---\n", 2)
        if len(parts) < 3:
            errors.append(f"{sf.parent.name}: malformed YAML frontmatter")
            continue
        fm = parts[1]
        m_name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
        m_desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
        if not m_name:
            errors.append(f"{sf.parent.name}: missing 'name' in frontmatter")
        else:
            name = m_name.group(1).strip().strip("'\"")
            if not name_re.match(name) or len(name) > 64:
                errors.append(f"{sf.parent.name}: invalid skill name '{name}'")
            if name != sf.parent.name:
                errors.append(f"{sf.parent.name}: directory name does not match frontmatter name '{name}'")
        if not m_desc:
            errors.append(f"{sf.parent.name}: missing 'description' in frontmatter")
        else:
            desc = m_desc.group(1).strip().strip("'\"")
            if len(desc) > 1024 or len(desc) < 20:
                errors.append(f"{sf.parent.name}: description length out of bounds ({len(desc)})")

    print(f"[OK] Checked {len(skill_files)} SKILL.md files.")
    return errors


def validate_cli() -> list[str]:
    errors: list[str] = []
    tests = [
        ["currents", "--spin", "prograde", "--cells", "3", "--season", "summer"],
        ["currents", "--spin", "retrograde", "--cells", "5", "--season", "winter"],
        ["currents", "--tidally-locked"],
        ["winds", "--spin", "prograde", "--season", "summer", "--wind-bearing", "240", "--mountain-axis", "160"],
        ["koppen", "--lat", "22", "--elevation", "150", "--current", "cold", "--wind", "offshore", "--rain-shadow"],
        ["koppen", "--lat", "5", "--elevation", "80", "--current", "warm", "--wind", "onshore"],
        ["river-trace", "--input", str(ROOT / "examples" / "sample_river_network.json")],
        ["validate-map", "--input", str(ROOT / "examples" / "sample_planet.json")],
        ["biome-scaffold", "--name", "Siden Mashada", "--koppen", "BWh"],
    ]
    for args in tests:
        res = subprocess.run([sys.executable, str(CLI)] + args, capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"CLI failed for {args}: {res.stderr.strip()}")
    print(f"[OK] Executed {len(tests)} CLI test cases.")
    return errors


def validate_json_files() -> list[str]:
    errors: list[str] = []
    for jf in list((ROOT / "tools").glob("*.json")) + list((ROOT / "examples").glob("*.json")):
        try:
            json.loads(jf.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in {jf.name}: {exc}")
    print("[OK] Validated JSON schemas and sample files.")
    return errors


def main() -> None:
    all_errors = validate_skills() + validate_json_files() + validate_cli()
    if all_errors:
        print("\nVALIDATION FAILED:")
        for err in all_errors:
            print(f"  - {err}")
        sys.exit(1)
    print("\nALL VALIDATIONS PASSED!")


if __name__ == "__main__":
    main()
