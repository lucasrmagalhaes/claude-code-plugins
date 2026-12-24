#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
errors: list[str] = []


def fail(path: Path, message: str) -> None:
    errors.append(f"{path.relative_to(ROOT)}: {message}")


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(path, f"JSON inválido ({exc})")
        return None


def frontmatter(path: Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(path, "sem frontmatter YAML no início do arquivo")
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        fail(path, "frontmatter YAML sem o fechamento ---")
        return None
    try:
        data = yaml.safe_load(text[4:end])
    except yaml.YAMLError as exc:
        fail(path, f"frontmatter YAML inválido ({exc})")
        return None
    if not isinstance(data, dict):
        fail(path, "frontmatter YAML não é um mapa")
        return None
    if not text[end + 5 :].strip():
        fail(path, "corpo vazio depois do frontmatter")
    return data


def require_text(path: Path, data: dict, key: str) -> None:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        fail(path, f"campo '{key}' ausente ou vazio")


marketplace_path = ROOT / ".claude-plugin" / "marketplace.json"
marketplace = load_json(marketplace_path)
plugin_dirs: list[Path] = []
if isinstance(marketplace, dict):
    for key in ("name", "owner", "plugins"):
        if key not in marketplace:
            fail(marketplace_path, f"campo '{key}' ausente")
    for entry in marketplace.get("plugins", []):
        source = entry.get("source")
        if not isinstance(source, str) or not source.startswith("./"):
            fail(marketplace_path, f"plugin {entry.get('name')!r} sem source relativo")
            continue
        plugin_dirs.append((ROOT / source).resolve())

for plugin_dir in plugin_dirs:
    manifest_path = plugin_dir / ".claude-plugin" / "plugin.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else None
    if manifest is None:
        if not manifest_path.exists():
            fail(plugin_dir, "sem .claude-plugin/plugin.json")
        continue
    name = manifest.get("name", "")
    if not KEBAB.match(name):
        fail(manifest_path, f"name {name!r} não está em kebab-case")
    for key in ("version", "description", "license"):
        if not manifest.get(key):
            fail(manifest_path, f"campo '{key}' ausente")

    for skill in sorted(plugin_dir.glob("skills/*/SKILL.md")):
        data = frontmatter(skill)
        if data is None:
            continue
        require_text(skill, data, "name")
        require_text(skill, data, "description")
        if data.get("name") != skill.parent.name:
            fail(skill, f"name {data.get('name')!r} difere da pasta {skill.parent.name!r}")

    for command in sorted(plugin_dir.glob("commands/*.md")):
        data = frontmatter(command)
        if data is not None:
            require_text(command, data, "description")

    for agent in sorted(plugin_dir.glob("agents/*.md")):
        data = frontmatter(agent)
        if data is None:
            continue
        require_text(agent, data, "name")
        require_text(agent, data, "description")
        if data.get("name") != agent.stem:
            fail(agent, f"name {data.get('name')!r} difere do arquivo {agent.stem!r}")

    for extra in sorted(plugin_dir.glob("skills/*/evals/*.json")):
        load_json(extra)

if errors:
    print("\n".join(errors))
    sys.exit(1)

print(f"Manifestos e frontmatter OK ({len(plugin_dirs)} plugin(s)).")
