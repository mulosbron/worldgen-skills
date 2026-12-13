# Vendored projects

These projects live in the package as ordinary files. Upstream license and attribution files are preserved with each project. Paths and versions record where the imported files came from.

| Path | Source | Revision | Import |
| --- | --- | --- | --- |
| `libraries/com.github.gdquest-demos.godot-4-procedural-generation` | [upstream](https://github.com/gdquest-demos/godot-4-procedural-generation) | `19c98cee16ed18e642b3ce178f4c649d56b334b2` | Checked-out commit |
| `libraries/com.github.majidmanzarpour.threejs-procedural-dungeon` | [upstream](https://github.com/majidmanzarpour/threejs-procedural-dungeon) | `0a2aa0980028cbbc77af6642b4232b45713dc5de` | Checked-out commit |
| `libraries/com.github.pablogila.tilemapdual` | [upstream](https://github.com/pablogila/TileMapDual) | `b4dc7750035432fc7ec76076589bed34721cb147` | Checked-out commit |
| `libraries/com.github.tensor2023.openpixel-rpg` | [upstream](https://github.com/tensor2023/OpenPixel-RPG) | `12e6feddcea5b4b2283826ec135ec07e6ee7ea50` | Checked-out commit |

## Restore local assets when a skill needs them

The package includes the source and documentation needed to discover its integrations. Bulk sprites, models, videos, archives, and previews stay in ignored paths. The table above records the upstream URL and revision.

1. Download the upstream archive at that revision or check it out in a temporary directory **outside this package**. Use the upstream release or Git LFS workflow for large models and data. For MotionBricks, check its pinned README for the available checkpoints and choose only the model required for the task.
2. Copy the required files to the recorded package path, preserving their paths relative to the upstream root. Copy only the assets needed for the task. Keep the upstream license and attribution with them. Never copy a `.git` directory or overwrite the packaged skill or adapter.
3. Check the files with `git check-ignore -- path/to/file` before publishing. If the upstream repository is unavailable, use an authorized local copy. Keep asset payloads outside Git.

| Imported path | Local files omitted |
| --- | ---: |
| `libraries/com.github.majidmanzarpour.threejs-procedural-dungeon` | 1 |
| `libraries/com.github.pablogila.tilemapdual` | 20 |
| `libraries/com.github.tensor2023.openpixel-rpg` | 18 |
