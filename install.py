#!/usr/bin/env python3
"""
install-opencode-skills.py — install collected OpenCode skills + token reducers.

Ways to apply (pick one):
  --global              Register collection dirs in the GLOBAL OpenCode config
                        (~/.config/opencode/opencode.json -> "skills" + "plugins"
                        arrays). Applies to EVERY project, merges live (no restart),
                        nothing is copied. Idempotent.
                        Roots are registered in PRIORITY ORDER: token-reduction
                        skills/plugins load FIRST, general skills/plugins after — so
                        token reduction runs before any other skill can burn tokens.
  --project [DIR]       Copy selected skills into DIR/.opencode/skills/ (default: cwd).
                        Token-reduction skills are copied first. Use --link for
                        symlinks (single source of truth).
  --project-config      Add skills entries to DIR/opencode.json instead of copying.
                        Entries are written in priority order.

Root selection (--global / --project / --project-config):
  --root DIR            Collection root (default: <script dir>/opencode-skills).
  --roots R1,R2         Comma-separated extra roots (repeatable). Registered/copied
                        in priority order: token reducers first.
  --root-priority N     Priority for --root (0 = token reducer, load first;
                        1 = general, load after). Auto-detected if omitted:
                        a root whose dir name is "opencode-tr" (or contains "tr")
                        is priority 0, everything else priority 1.

Token control:
  --mute GLOB           set disable-model-invocation: true on matching skill ids
                        (skill stays installed + loadable via @id, but is NOT
                        advertised in the model's skill list -> saves prompt tokens
                        every step)
  --unmute GLOB         reverse of --mute

Inspection:
  --status              collections, counts, estimated advertised-token overhead,
                        global config state (skills + plugins arrays)
  --list [GLOB]         list skills (id, collection, priority, muted, description)

Other:
  --uninstall-global    remove all registered roots from global config
  --dry-run             show what would change, change nothing
  --force               with --project: overwrite existing skills
  -h, --help

Examples:
  ./install-opencode-skills.py --roots opencode-tr,opencode-skills --global
  ./install-opencode-skills.py --root opencode-tr --root-priority 0 --global
  ./install-opencode-skills.py --status
  ./install-opencode-skills.py --mute 'godot-*' --mute 'qt-*'
  ./install-opencode-skills.py --project ~/myrepo --roots opencode-tr
  ./install-opencode-skills.py --uninstall-global
"""

import argparse
import filecmp
import fnmatch
import json
import os
import re
import shutil
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = SCRIPT_DIR / "opencode-skills"
DEFAULT_TR_ROOT = SCRIPT_DIR / "opencode-tr"

FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.S)

# --------------------------------------------------------------------------- skill / plugin tree

def iter_skills(root: Path, priority: int):
    """Yield dicts for every top-level skill (dirs containing SKILL.md).

    Nested SKILL.md files inside a skill dir (subskills) are skipped: OpenCode
    treats a dir containing SKILL.md as one skill and does not search inside it.
    """
    if not root.is_dir():
        sys.exit(f"error: collection root not found: {root}")
    for skill_md in sorted(root.rglob("SKILL.md")):
        sdir = skill_md.parent
        rel = sdir.relative_to(root)
        parts = rel.parts
        # top-level only: no SKILL.md in any ancestor between root and sdir
        if any((root.joinpath(*parts[:i]) / "SKILL.md").is_file() for i in range(1, len(parts))):
            continue
        collection = parts[0] if len(parts) > 1 else "(root)"
        sid = parts[-1]
        fm, fm_raw, _body = split_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
        yield {
            "id": sid,
            "path": sdir,
            "skill_md": skill_md,
            "collection": collection,
            "root": str(root),
            "priority": priority,
            "description": fm.get("description", "").strip(),
            "muted": is_muted(fm_raw),
            "type": "skill",
        }


PLUGIN_NAME_RE = re.compile(r"^(plugin|index|tokeneconomizer|graphify|rtk|context-mode|ponytail)\.(js|ts)$")


def iter_plugins(root: Path, priority: int):
    """Yield OpenCode plugin files (.js / .ts) found under a collection root.

    Heuristic: a .js/.ts file that looks like an OpenCode plugin entry point:
      - lives in a dir named plugin/plugins/opencode, or
      - is named plugin.js/plugin.ts (any depth), or
      - is named index.js/index.ts inside a plugin/plugins/opencode/.opencode/plugins dir, or
      - matches *-opencode.js / *-opencode.ts.
    Excludes node_modules, dist, build, references, __pycache__, assets, examples,
    docs, samples, tests, benchmarks (sample-project files are not plugins).
    """
    if not root.is_dir():
        return
    skip_parts = ("node_modules", "dist", "build", "references", "__pycache__", ".git",
                  "assets", "examples", "docs", "samples", "sample", "fixtures",
                  "test", "tests", "benchmark", "benchmarks")
    for p in sorted(root.rglob("*.js")) + sorted(root.rglob("*.ts")):
        rel = p.relative_to(root)
        parts = rel.parts
        if any(part in skip_parts for part in parts):
            continue
        name = p.name
        in_plugin_dir = any(part in ("plugin", "plugins", "opencode") for part in parts[:-1])
        is_dot_opencode_plugin = ".opencode" in parts and "plugins" in parts
        is_plugin_entry = name in ("plugin.js", "plugin.ts")
        is_index_entry = name in ("index.js", "index.ts") and (in_plugin_dir or is_dot_opencode_plugin)
        is_opencode_suffix = bool(re.match(r".*-opencode\.(js|ts)$", name))
        # file or an ancestor dir mentions "opencode", at shallow depth (top-level
        # plugin files like graphify-opencode-plugin.js / tokeneconomizer.ts)
        opencode_named = "opencode" in name.lower() or any(
            "opencode" in part.lower() for part in parts[:-1]
        )
        is_opencode_related = opencode_named and len(parts) <= 3
        if (in_plugin_dir or is_plugin_entry or is_index_entry
                or is_opencode_suffix or is_dot_opencode_plugin or is_opencode_related):
            yield {
                "id": str(rel),
                "path": p,
                "root": str(root),
                "priority": priority,
                "type": "plugin",
            }


def split_frontmatter(text: str):
    """Return (fm_dict, fm_raw, body). Handles top-level keys and folded/literal
    block scalars (description: > ...). Nested keys are ignored for the dict;
    muting is detected on the raw text instead."""
    m = FM_RE.match(text)
    if not m:
        return {}, "", text
    fm_text, body = m.group(1), text[m.end():]
    lines = fm_text.splitlines()
    fm = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        km = re.match(r"^([\w./-]+):\s*(.*)$", line)
        if not km:
            i += 1  # indented/continuation line, not a top-level key
            continue
        key, v = km.group(1), km.group(2).strip()
        if v in (">", "|", ">-", "|-", ">+", "+"):
            block = []
            i += 1
            while i < len(lines) and lines[i].startswith((" ", "\t")) and lines[i].strip():
                block.append(lines[i].strip())
                i += 1
            fm[key] = " ".join(block)
            continue
        fm[key] = v
        i += 1
    return fm, fm_text, body


def is_muted(fm_raw: str) -> bool:
    if re.search(r"^disable-model-invocation:\s*true", fm_raw, re.M | re.I):
        return True
    if re.search(r"autoinvoke:\s*false", fm_raw, re.I):
        return True
    return False


def desc_tokens(skills) -> int:
    return sum(len(s["description"]) for s in skills) // 4


# --------------------------------------------------------------------------- JSONC config

def parse_jsonc(text: str):
    """Parse JSON, tolerating // and /* */ comments and trailing commas."""
    out, i, n = [], 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\":
                if i + 1 < n:
                    out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j == -1 else j
            continue
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j == -1 else j + 2
            continue
        out.append(c)
        i += 1
    stripped = re.sub(r",(\s*[}\]])", r"\1", "".join(out))
    return json.loads(stripped)


def find_array_span(text: str, key: str):
    """Return (start, end) indices of the top-level "key": [...] array, or None."""
    m = re.search(r'"' + re.escape(key) + r'"\s*:\s*\[', text)
    if not m:
        return None
    i = m.end() - 1  # at '['
    depth, in_str = 0, False
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return (m.start(), i + 1)
        i += 1
    return None


def config_set_array(path: Path, key: str, entries: list, dry_run: bool = False):
    """Set the top-level `key` array to exactly `entries` (in order), preserving
    the rest of the file (comments, trailing commas, other keys)."""
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if not text.strip():
        text = "{}"
    obj = parse_jsonc(text)  # raises on genuinely broken JSON

    if entries:
        items = "\n".join(
            f'    "{e}"' + ("," if i < len(entries) - 1 else "")
            for i, e in enumerate(entries)
        )
        arr_text = f"[\n{items}\n  ]"
    else:
        arr_text = "[]"

    span = find_array_span(text, key)
    if span is None:
        # insert a fresh array after the opening brace
        brace = text.find("{")
        rest = text[brace + 1:]
        needs_comma = rest.strip() not in ("", "}")
        insert = f'\n  "{key}": {arr_text}' + ("," if needs_comma else "") + "\n"
        # keep rest as-is (it starts with newline + indent); insert already ends
        # with newline, so the result is valid JSON even with a blank line.
        new_text = text[:brace + 1] + insert + rest
        if not new_text.endswith("\n"):
            new_text += "\n"
    else:
        new_text = text[:span[0]] + f'"{key}": {arr_text}' + text[span[1]:]

    if dry_run:
        print(f"  [dry-run] would set \"{key}\" array to {len(entries)} entr"
              f"ies in {path}")
        for e in entries:
            print(f"      {e}")
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new_text, encoding="utf-8")
    print(f"  set \"{key}\" array to {len(entries)} entr{'y' if len(entries)==1 else 'ies'} in {path}")
    return True


# --------------------------------------------------------------------------- OpenCode plugin management

# NPM package names for token-reducer plugins that are published on npm.
# Local .js/.ts plugin files (not on npm) are copied to ~/.config/opencode/plugins/
# and OpenCode scans that directory automatically.
NPM_PLUGINS = [
    ("graphifyy", "graphify knowledge-graph plugin"),
    ("context-mode", "context-mode context-window saver"),
    ("token-optimizer-opencode", "token-optimizer context quality scoring"),
]


def run_opencode_plugin_add(package: str, dry_run: bool = False) -> bool:
    """Install an OpenCode plugin from an npm/Git package specifier."""
    if dry_run:
        print(f"  [dry-run] would run: opencode plugin add {package}")
        return True
    import subprocess
    try:
        result = subprocess.run(
            ["opencode", "plugin", "add", package],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            print(f"  installed plugin: {package}")
            return True
        else:
            print(f"  failed to install plugin {package}: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"  error installing plugin {package}: {e}")
        return False


def run_opencode_plugin_remove(package: str, dry_run: bool = False) -> bool:
    """Remove an OpenCode plugin."""
    if dry_run:
        print(f"  [dry-run] would run: opencode plugin remove {package}")
        return True
    import subprocess
    try:
        result = subprocess.run(
            ["opencode", "plugin", "remove", package],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            print(f"  removed plugin: {package}")
            return True
        else:
            print(f"  failed to remove plugin {package}: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"  error removing plugin {package}: {e}")
        return False


def install_local_plugins(plugins: list, dry_run: bool = False):
    """Copy local .js plugin files to ~/.config/opencode/plugins/ so OpenCode
    scans them automatically. Returns list of (plugin_id, local_path) tuples."""
    plugin_dir = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "opencode" / "plugins"
    installed = []
    for pl in plugins:
        src = pl["path"]
        if src.suffix != ".js":
            # .ts files are not auto-scanned by OpenCode; skip with a note
            print(f"  skip (not .js): {src} — TypeScript plugins need manual setup")
            continue
        dst = plugin_dir / src.name
        if dry_run:
            print(f"  [dry-run] would copy {src} -> {dst}")
            installed.append((pl["id"], str(dst)))
            continue
        plugin_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        # Copy sibling .mjs/.cjs files referenced by re-exports (e.g. index.js
        # that does `export { default } from './ponytail.mjs'`)
        siblings = list(src.parent.glob("*.mjs")) + list(src.parent.glob("*.cjs"))
        for sibling in siblings:
            shutil.copy2(sibling, plugin_dir / sibling.name)
        print(f"  installed local plugin: {src.name}")
        installed.append((pl["id"], str(dst)))
    return installed


def list_installed_plugins() -> list:
    """Return list of installed plugin IDs from `opencode plugin list`."""
    import subprocess
    try:
        result = subprocess.run(
            ["opencode", "plugin", "list"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            return []
        lines = result.stdout.strip().split("\n")
        # Skip header line, parse plugin IDs from first column.
        # When OpenCode can't determine an ID, it shows "-"; in that case
        # use the source path's basename instead.
        plugins = []
        for line in lines[1:]:
            parts = line.split()
            if not parts:
                continue
            pid = parts[0]
            if pid == "-":
                # Try to get basename from source (last column)
                pid = parts[-1].split("/")[-1] if len(parts) > 1 else "unknown"
            plugins.append(pid)
        return plugins
    except Exception:
        return []


def global_config_paths():
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "opencode"
    return [base / "opencode.json", base / "opencode.jsonc"]


def find_global_config():
    for p in global_config_paths():
        if p.exists():
            return p
    return None


def auto_priority(root: Path) -> int:
    name = root.name.lower()
    if "tr" in name or "token" in name or "reducer" in name:
        return 0
    return 1


# --------------------------------------------------------------------------- commands

def collect_roots(args, require_both_defaults: bool = False):
    """Return list of (root_path, priority) in priority order.

    --root (single, with --root-priority override) plus --roots (repeatable,
    comma-separated). Auto-detect priority if not overridden.

    If neither --root nor --roots is explicitly given, both default roots
    (opencode-tr priority 0, opencode-skills priority 1) are returned.
    """
    roots = []
    seen = set()
    roots_specified = bool(args.roots) or args.root != str(DEFAULT_ROOT)
    for r in args.roots:
        for part in r.split(","):
            part = part.strip()
            if not part:
                continue
            p = Path(part).expanduser().resolve()
            if p in seen:
                continue
            seen.add(p)
            roots.append((p, auto_priority(p)))
    if not roots_specified:
        # Use both defaults: token reducers first, then general skills
        for p, prio in [(DEFAULT_TR_ROOT, 0), (DEFAULT_ROOT, 1)]:
            if p not in seen:
                seen.add(p)
                roots.append((p, prio))
    elif args.root:
        p = Path(args.root).expanduser().resolve()
        if p not in seen:
            prio = args.root_priority if args.root_priority is not None else auto_priority(p)
            roots.append((p, prio))
    # sort: priority 0 first, stable within priority
    roots.sort(key=lambda x: x[1])
    return roots


def cmd_status(args):
    roots = collect_roots(args)
    if not roots:
        # fall back to default root
        roots = [(Path(args.root).expanduser().resolve(), auto_priority(Path(args.root)))]
    all_skills = []
    all_plugins = []
    for root, prio in roots:
        if root.is_dir():
            all_skills.extend(iter_skills(root, prio))
            all_plugins.extend(iter_plugins(root, prio))
    if not all_skills and not all_plugins:
        print(f"No skills or plugins found under: {[str(r) for r, _ in roots]}")
        return

    collections = {}
    for s in all_skills:
        c = collections.setdefault(s["collection"], {"n": 0, "tok": 0, "muted": 0, "prio": s["priority"]})
        c["n"] += 1
        c["tok"] += len(s["description"]) // 4
        c["muted"] += s["muted"]

    print("Collections:")
    print(f"{'collection':<30} {'skills':>6} {'~tok':>7} {'muted':>6} {'pri':>4}")
    for name, c in sorted(collections.items(), key=lambda kv: (kv[1]["prio"], -kv[1]["n"])):
        print(f"{name:<30} {c['n']:>6} {c['tok']:>7} {c['muted']:>6} {c['prio']:>4}")

    advertised = [s for s in all_skills if not s["muted"]]
    print(f"\nTotal skills: {len(all_skills)} | advertised: {len(advertised)} | muted: {len(all_skills) - len(advertised)}")
    print(f"Plugins found: {len(all_plugins)}")
    print(f"Estimated overhead in EVERY model step (advertised skills only): ~{desc_tokens(advertised):,} tokens")

    # plugin list
    if all_plugins:
        print("\nPlugins (in load order):")
        for p in sorted(all_plugins, key=lambda x: (x["priority"], x["id"])):
            mark = "TOKEN-REDUCER" if p["priority"] == 0 else "general"
            print(f"  [{p['priority']}] {p['id']:<32} {mark}  {p['path']}")

    cfg = find_global_config()
    if cfg is None:
        print("\nGlobal config: none found (run --global to create)")
    else:
        try:
            obj = parse_jsonc(cfg.read_text(encoding="utf-8"))
            skills = obj.get("skills", [])
            print(f"\nGlobal config: {cfg}")
            print(f"  skills array: {len(skills)} entr{'y' if len(skills)==1 else 'ies'}")
            for e in skills:
                mark = "  <- token-reducer" if any(str(Path(e)).startswith(str(r)) for r, pr in roots if pr == 0) else ""
                print(f"    {e}{mark}")
            # Show actually installed plugins (from opencode plugin list)
            installed = list_installed_plugins()
            if installed:
                print(f"  installed plugins ({len(installed)}):")
                for p in installed:
                    print(f"    {p}")
            else:
                print("  installed plugins: none (run --global to install)")
        except Exception as e:
            print(f"\nGlobal config: {cfg} (parse error: {e})")


def cmd_list(args):
    roots = collect_roots(args)
    if not roots:
        roots = [(Path(args.root).expanduser().resolve(), auto_priority(Path(args.root)))]
    pattern = args.glob or "*"
    prio_names = {0: "TOKEN-REDUCER", 1: "general    "}
    for root, prio in roots:
        if not root.is_dir():
            continue
        for s in iter_skills(root, prio):
            if fnmatch.fnmatch(s["id"], pattern) or fnmatch.fnmatch(s["collection"], pattern):
                mark = "MUTED " if s["muted"] else ""
                print(f"{mark}[{s['priority']}] {prio_names[s['priority']]} {s['id']:<42} [{s['collection']}] {s['description'][:80]}")


def select_skills(skills, args):
    sel = skills
    if args.category:
        sel = [s for s in sel if s["collection"] == args.category]
    if args.only:
        wanted = {x.strip() for x in args.only.split(",") if x.strip()}
        sel = [s for s in sel if s["id"] in wanted]
    return sel


def cmd_project(args):
    roots = collect_roots(args)
    if not roots:
        sys.exit("error: no collection roots specified (use --root or --roots)")
    dest = Path(args.project_dir).expanduser().resolve()
    all_skills = []
    for root, prio in roots:
        all_skills.extend(iter_skills(root, prio))
    # order: token reducers (priority 0) first, then general (priority 1)
    all_skills.sort(key=lambda s: (s["priority"], s["collection"], s["id"]))
    sel = select_skills(all_skills, args)
    if not sel:
        sys.exit("error: selection matched no skills")
    if args.project_config:
        # register root dirs in project config, priority order
        entries = [str(r) for r, _ in roots]
        # find project config
        cfg = dest / "opencode.json"
        if not cfg.exists():
            cfg = dest / ".opencode" / "opencode.json"
        config_set_array(cfg, "skills", entries, dry_run=args.dry_run)
        return
    target = dest / ".opencode" / "skills"
    target.mkdir(parents=True, exist_ok=True)
    added = skipped = 0
    for s in sel:
        dst = target / s["id"]
        if dst.exists():
            if args.force:
                shutil.rmtree(dst)
            elif trees_equal(s["path"], dst):
                skipped += 1
                continue
            else:
                print(f"  conflict (use --force to overwrite): {dst}")
                skipped += 1
                continue
        if args.link:
            dst.symlink_to(s["path"], target_is_directory=True)
        else:
            shutil.copytree(s["path"], dst)
        added += 1
    verb = "linked" if args.link else "copied"
    print(f"{verb} {added} skills into {target} ({skipped} skipped)")


def trees_equal(a: Path, b: Path) -> bool:
    cmp = filecmp.dircmp(str(a), str(b))
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return False
    return all(trees_equal(a / d, b / d) for d in cmp.common_dirs)


def cmd_mute(args):
    roots = collect_roots(args)
    if not roots:
        roots = [(Path(args.root).expanduser().resolve(), auto_priority(Path(args.root)))]
    globs = args.mute + args.unmute
    changed = 0
    for root, prio in roots:
        for s in iter_skills(root, prio):
            full = f"{s['collection']}/{s['id']}"
            if not any(fnmatch.fnmatch(s["id"], g) or fnmatch.fnmatch(full, g) for g in globs):
                continue
            if set_mute(s["skill_md"], not args.unmute, dry_run=args.dry_run):
                changed += 1
                print(f"  {'muted' if not args.unmute else 'unmuted'}: {s['id']}")
    print(f"{changed} skills updated" + (" [dry-run]" if args.dry_run else ""))


def set_mute(skill_md: Path, mute: bool, dry_run: bool = False) -> bool:
    text = skill_md.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    if not m:
        print(f"  no frontmatter, skipped: {skill_md}")
        return False
    fm, body = m.group(1), text[m.end():]
    has = re.search(r"^disable-model-invocation:\s*\S+", fm, re.M)
    if mute and has:
        return False
    if not mute and not has:
        return False
    if mute:
        new_fm = fm + "\ndisable-model-invocation: true"
    else:
        new_fm = re.sub(r"^disable-model-invocation:\s*\S+\n?", "", fm, flags=re.M).rstrip("\n")
    new_text = f"---\n{new_fm}\n---\n{body}"
    if not dry_run:
        skill_md.write_text(new_text, encoding="utf-8")
    return True


# --------------------------------------------------------------------------- global registration (ordered)

def cmd_global(args):
    roots = collect_roots(args)
    if not roots:
        sys.exit("error: no collection roots specified (use --root or --roots)")
    paths = global_config_paths()
    cfg = find_global_config() or paths[0]
    try:
        parse_jsonc(cfg.read_text(encoding="utf-8")) if cfg.exists() else None
    except Exception as e:
        sys.exit(f"error: {cfg} is not parseable ({e}); fix it first")

    # Build ordered entries: priority 0 (token reducers) first, then priority 1
    skill_entries = [str(r) for r, p in roots]

    # Collect plugins from all roots (priority 0 first)
    all_plugins = []
    for root, prio in roots:
        for pl in iter_plugins(root, prio):
            all_plugins.append(pl)
    all_plugins.sort(key=lambda x: (x["priority"], x["id"]))

    # Split into npm-installable and local-file plugins
    npm_packages = [p for p in NPM_PLUGINS if any(
        pl["id"].endswith(p[0].split("-")[-1]) or p[0] in str(pl["path"])
        for pl in all_plugins
    )]
    # Also match by plugin path patterns
    npm_path_map = {
        "graphifyy": "graphify-opencode-plugin.js",
        "context-mode": "context-mode/opencode/plugin.js",
        "token-optimizer-opencode": "token-optimizer-collection/opencode-plugin/src/plugin.ts",
    }
    local_plugins = []
    for pl in all_plugins:
        rel = Path(str(pl["path"])).relative_to(Path(pl["root"]))
        is_npm = any(
            npm_path_map.get(pkg) and str(rel).endswith(npm_path_map[pkg])
            for pkg, _ in NPM_PLUGINS
        )
        if not is_npm:
            local_plugins.append(pl)

    if args.dry_run:
        print(f"  [dry-run] would set \"skills\" array to {len(skill_entries)} entr"
              f"ies in {cfg} (token reducers first):")
        for e in skill_entries:
            print(f"      {e}")
        for pkg, desc in NPM_PLUGINS:
            print(f"  [dry-run] would run: opencode plugin add {pkg}  ({desc})")
        for pl in local_plugins:
            print(f"  [dry-run] would copy local plugin: {pl['path']} -> ~/.config/opencode/plugins/")
        return

    # Register skills (priority order)
    config_set_array(cfg, "skills", skill_entries)

    # Install npm plugins
    print("\nInstalling OpenCode plugins (npm packages):")
    for pkg, desc in NPM_PLUGINS:
        # Only install if we have a matching local plugin file (i.e. it's collected)
        has_local = any(
            npm_path_map.get(pkg) and str(Path(pl["path"]).relative_to(Path(pl["root"]))).endswith(npm_path_map[pkg])
            for pl in all_plugins
        )
        if has_local:
            run_opencode_plugin_add(pkg, dry_run=False)

    # Install local .js plugin files
    print("\nInstalling local OpenCode plugins:")
    install_local_plugins(local_plugins, dry_run=False)

    print("\nDone. OpenCode reloads config live — every new project now sees these skills.")
    print("Token reducers are registered FIRST so they load before general skills/plugins.")
    print("Run --status to see advertised overhead; consider --mute for bulk packs.")


def cmd_uninstall_global(args):
    roots = collect_roots(args)
    if not roots:
        sys.exit("error: no collection roots specified")
    cfg = find_global_config()
    if cfg is None:
        sys.exit("error: no global opencode config found")
    skill_entries = [str(r) for r, _ in roots]
    config_remove_array_entries(cfg, "skills", skill_entries, dry_run=args.dry_run)

    # Remove npm plugins
    for pkg, _ in NPM_PLUGINS:
        run_opencode_plugin_remove(pkg, dry_run=args.dry_run)

    # Remove local plugin files
    if not args.dry_run:
        plugin_dir = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "opencode" / "plugins"
        if plugin_dir.is_dir():
            all_plugins = []
            for root, prio in roots:
                all_plugins.extend(iter_plugins(root, prio))
            for pl in all_plugins:
                dst = plugin_dir / pl["path"].name
                if dst.exists():
                    dst.unlink()
                    print(f"  removed local plugin: {dst.name}")
                    # Also remove sibling .mjs/.cjs files
                    for sibling in plugin_dir.glob(f"{pl['path'].stem}.*"):
                        if sibling != dst and sibling.suffix in (".mjs", ".cjs"):
                            sibling.unlink()
                            print(f"  removed local plugin sibling: {sibling.name}")


# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="collection root dir")
    ap.add_argument("--root-priority", type=int, choices=[0, 1], default=None,
                    help="priority for --root (0=token reducer first, 1=general). Auto-detected if omitted")
    ap.add_argument("--roots", action="append", default=[], metavar="R1,R2",
                    help="comma-separated extra collection roots (repeatable), priority order")
    ap.add_argument("--global", dest="do_global", action="store_true", help="register in global config (all projects)")
    ap.add_argument("--uninstall-global", action="store_true", help="remove global registration")
    ap.add_argument("--project", nargs="?", const=".", metavar="DIR", help="copy/link skills into DIR/.opencode/skills")
    ap.add_argument("--project-config", action="store_true", help="add skills entries to project config instead of copying")
    ap.add_argument("--link", action="store_true", help="with --project: symlink instead of copy")
    ap.add_argument("--category", help="only this collection dir")
    ap.add_argument("--only", help="comma-separated skill ids")
    ap.add_argument("--mute", action="append", default=[], metavar="GLOB", help="hide from model list (token savings)")
    ap.add_argument("--unmute", action="append", default=[], metavar="GLOB")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--list", nargs="?", const="*", metavar="GLOB")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.status:
        return cmd_status(args)
    if args.list is not None:
        args.glob = args.list
        return cmd_list(args)
    if args.mute or args.unmute:
        return cmd_mute(args)
    if args.uninstall_global:
        return cmd_uninstall_global(args)
    if args.do_global:
        return cmd_global(args)
    if args.project is not None:
        args.project_dir = args.project
        return cmd_project(args)

    ap.print_help()


if __name__ == "__main__":
    main()