#!/usr/bin/env python3
"""Read-only disk inventory; never equate cached skills with runtime discovery."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import stat
import sys
import tomllib

MAX_BYTES = 1024 * 1024


def metadata(path):
    """Safe YAML parsing, with duplicate keys rejected instead of overwritten."""
    import yaml

    class UniqueLoader(yaml.SafeLoader):
        pass

    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError("duplicate or non-string YAML key")
            result[key] = loader.construct_object(value_node, deep=deep)
        return result

    UniqueLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping
    )
    # Do not open pipes/devices or follow an unexpected SKILL.md link.
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise ValueError("not a bounded regular SKILL.md")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing frontmatter")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError("unterminated frontmatter")
    data = yaml.load("\n".join(lines[1:end]), Loader=UniqueLoader)
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a mapping")
    for key in ("name", "description"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError("missing or non-string " + key)
    return {key: data[key] for key in ("name", "description")}


def inventory(codex_home, repo_root, runtime_paths=None, personal_roots=()):
    home, repo = codex_home.resolve(), repo_root.resolve()
    if not home.is_dir():
        raise ValueError("CODEX_HOME does not exist")
    personal = {repo / ".agents" / "skills", *(p.resolve() for p in personal_roots)}
    lock = json.loads((repo / "skills.lock.json").read_text())
    locked = {s["name"] for source in lock["sources"] for s in source["skills"]}
    rows, errors = [], []
    runtime = None if runtime_paths is None else {
        str(Path(p).expanduser().resolve()) for p in runtime_paths
    }

    def add(directory, origin, plugin=None):
        file = directory / "SKILL.md"
        try:
            resolved = directory.resolve(strict=True)
            data = metadata(resolved / "SKILL.md")
            rows.append({
                "origin": origin, "plugin": plugin, "name": data["name"],
                "path": str(file), "resolved_path": str(resolved / "SKILL.md"),
                "linked": directory.is_symlink(),
                "name_chars": len(data["name"]),
                "description_chars": len(data["description"]),
                "runtime_observed": None if runtime is None else
                    str(resolved / "SKILL.md") in runtime,
            })
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append({"path": str(file), "error_type": type(exc).__name__})
        except Exception as exc:
            # YAML parser errors may contain private source text; report only type.
            errors.append({"path": str(file), "error_type": type(exc).__name__})

    skill_root = home / "skills"
    if skill_root.is_dir():
        for directory in sorted(skill_root.iterdir()):
            if directory.name == ".system":
                if directory.is_dir() and not directory.is_symlink():
                    for child in sorted(directory.iterdir()):
                        if child.is_dir() or child.is_symlink():
                            add(child, "system")
                continue
            if directory.name.startswith("."):
                continue
            if directory.is_dir() or directory.is_symlink():
                origin = "unknown"
                try:
                    resolved = directory.resolve(strict=True)
                    if resolved.parent in personal:
                        origin = "personal"
                    elif directory.name in locked and not directory.is_symlink():
                        origin = "locked_candidate"
                except (OSError, RuntimeError):
                    pass
                add(directory, origin)

    # Enumerate only conventional cache/marketplace/plugin/version/skills trees.
    # Never recursively follow symlinks, node_modules, or unrelated cached files.
    cache = home / "plugins" / "cache"
    def directories(path):
        if not path.is_dir() or path.is_symlink():
            return []
        return [p for p in sorted(path.iterdir()) if p.is_dir() and not p.is_symlink()]
    for market in directories(cache):
        for plugin in directories(market):
            for version in directories(plugin):
                for directory in directories(version / "skills"):
                    add(directory, "plugin_cache", plugin.name + "@" + market.name)
    enabled = None
    config = home / "config.toml"
    if config.exists():
        try:
            plugins = tomllib.loads(config.read_text()).get("plugins", {})
            if not isinstance(plugins, dict):
                raise ValueError("plugins must be a table")
            enabled = sorted(k for k, v in plugins.items()
                             if isinstance(v, dict) and v.get("enabled") is True)
        except (OSError, ValueError):
            errors.append({"path": str(config), "error_type": "invalid_config"})
    counts = Counter(row["origin"] for row in rows)
    chars = defaultdict(lambda: {"name_chars": 0, "description_chars": 0})
    names = defaultdict(list)
    for row in rows:
        for key in ("name_chars", "description_chars"):
            chars[row["origin"]][key] += row[key]
        names[row["name"]].append(row["path"])
    observed = {r["resolved_path"] for r in rows if r["runtime_observed"]}
    return {
        "schema_version": 1, "scope": "disk_inventory_not_runtime_or_token_measurement",
        "counts_by_origin": dict(counts), "characters_by_origin": dict(chars),
        "duplicates": {n: paths for n, paths in names.items() if len(paths) > 1},
        "configured_enabled_plugins": enabled,
        "runtime_evidence": "not_supplied" if runtime is None else "user_supplied_path_list",
        "unmatched_runtime_paths": [] if runtime is None else sorted(runtime - observed),
        "skills": rows, "errors": errors,
        "notes": [
            "locked_candidate identifies a lock entry, not a verified tree hash.",
            "Plugin cache versions are disk entries, not evidence of active versions.",
            "Character counts are not token usage, billing, or savings measurements.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path,
                        default=Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))))
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--runtime-paths", type=Path,
                        help="JSON list of SKILL.md paths observed in a fresh Codex run")
    parser.add_argument("--personal-root", type=Path, action="append", default=[],
                        help="Additional verified personal Skill source directory")
    args = parser.parse_args()
    try:
        import yaml  # noqa: F401
        paths = None if args.runtime_paths is None else json.loads(args.runtime_paths.read_text())
        if paths is not None and (not isinstance(paths, list) or
                                  any(not isinstance(p, str) for p in paths)):
            raise ValueError("runtime paths must be a JSON string array")
        report = inventory(args.codex_home, args.repo_root, paths, args.personal_root)
    except ImportError:
        parser.exit(2, "Requires Python 3.11+ and PyYAML; no files were changed.\n")
    except (OSError, ValueError):
        parser.exit(2, "Invalid or unreadable audit input; no files were changed.\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
