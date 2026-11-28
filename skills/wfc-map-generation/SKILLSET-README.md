# WFC Map Generation Skillset

Complete, ready-to-use **Skills, Tools, Scripts, References, and Tests** for deterministic two-pass Wave Function Collapse (WFC) 2D map generation, extracted and engineered from the SpriteCook WFC pixel-art village guide.

## Contents

```text
wfc-map-generation-skillset/
├── README.md
├── skills/
│   ├── wfc-map-generator/           # Main Agent Skill (Claude Code / Cursor / Codex / Gemini)
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── algorithm-spec.md
│   │   │   ├── village-ruleset.md
│   │   │   ├── engine-porting-guide.md
│   │   │   └── pitfalls-and-patterns.md
│   │   └── assets/
│   │       ├── village_layout_rules.json
│   │       └── village_detail_rules.json
│   ├── wfc-ruleset-designer/        # Agent Skill for custom biomes, dungeons, interiors, chunks
│   │   └── SKILL.md
│   └── wfc-map-validator/           # Agent Skill for 200-seed invariant testing & debugging
│       └── SKILL.md
├── tools/
│   ├── wfc_cli.py                   # CLI: generate (ASCII/JSON/PNG), benchmark, debug-steps
│   ├── validate_ruleset.py          # Standalone JSON ruleset validator & contradiction tester
│   └── mcp_wfc_tool_spec.json       # MCP / tool-calling JSON schema definitions
└── scripts/
    ├── python/
    │   ├── wfc.py                   # Exact bit-compatible Python port of wfc.gd (Park-Miller RNG)
    │   ├── village.py               # Exact Python port of village.gd (Pass 1 + dual-grid + Pass 2)
    │   ├── render_debug.py          # ASCII + Pillow colored-shape PNG + entropy debug renderer
    │   └── test_village.py          # Automated verification suite (200 layout + 12 detail seeds)
    ├── godot/
    │   ├── wfc.gd                   # Tested Godot 4.6 GDScript solver
    │   ├── village.gd               # Tested Godot 4.6 two-pass village generator
    │   └── test_village.gd          # Headless Godot 4.x verification script
    └── unity/
        └── WfcSolver.cs             # Unity C# ulong bitmask solver port
```

## Quick Start

### 1. Run the Automated Test Suite (Python 3)

```bash
python3 scripts/python/test_village.py
```

### 2. Generate a Map (ASCII, PNG, JSON)

```bash
python3 tools/wfc_cli.py generate --seed 1 --png out/village_1.png --json out/village_1.json
```

### 3. Benchmark Seeds & Inspect Placement Histograms

```bash
python3 tools/wfc_cli.py benchmark --seeds 200 --detail-seeds 12
```

### 4. Inspect Entropy / Remaining Options Step by Step

```bash
python3 tools/wfc_cli.py debug-steps --seed 1 --steps 5
```

### 5. Validate Any Custom JSON Ruleset

```bash
python3 tools/validate_ruleset.py skills/wfc-map-generator/assets/village_layout_rules.json --seeds 100
```

### 6. Use the Agent Skills

Copy any folder inside `skills/` (`wfc-map-generator`, `wfc-ruleset-designer`, `wfc-map-validator`) into your coding agent's skills directory (e.g., `.claude/skills/`, `.cursor/skills/`, or upload via Gemini Skills UI).

---

Source attribution: Based on [SpriteCook — Wave function collapse for pixel art maps, explained](https://www.spritecook.ai/blog/wave-function-collapse-explained).
