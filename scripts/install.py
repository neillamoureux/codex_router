#!/usr/bin/env python3
"""Install the model router into a user account or a project."""

import argparse
import difflib
import os
from pathlib import Path
import stat
import sys
import tempfile


REPO = Path(__file__).resolve().parent.parent
SKILL_FILES = ("SKILL.md", "references/worker-contract.md")
AGENT_FILES = ("model_router_routine.toml", "model_router_complex.toml")


def main():
    args = parse_args()
    pairs = files_for(args.project)
    actions = build_plan(pairs, args.mode)
    show_plan(actions, args)
    if args.apply:
        apply_actions(actions, args.mode)
        print("Installation complete. Restart Codex to pick up changes.")
    else:
        print("No files changed. Pass --apply to perform these actions.")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, metavar="ROOT", help="install into this project instead of the user account")
    parser.add_argument("--mode", choices=("copy", "symlink"), default="copy")
    parser.add_argument("--diff", action="store_true", help="show effective content differences")
    parser.add_argument("--color", choices=("auto", "always", "never"), default="auto", help="diff color mode (default: auto)")
    parser.add_argument("--apply", action="store_true", help="perform the planned changes")
    if len(sys.argv) == 1:
        parser.print_help()
        print()
    return parser.parse_args()


def destination_dirs(project):
    if project is None:
        skill_dir = Path.home() / ".agents/skills/model-router"
        codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
        return skill_dir, codex_home / "agents"
    root = project.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not an existing directory: {root}")
    return root / ".agents/skills/model-router", root / ".codex/agents"


def files_for(project):
    skill_dir, agents_dir = destination_dirs(project)
    skill_pairs = [(REPO / ".agents/skills/model-router" / name, skill_dir / name) for name in SKILL_FILES]
    agent_pairs = [(REPO / ".codex/agents" / name, agents_dir / name) for name in AGENT_FILES]
    return skill_pairs + agent_pairs


def build_plan(pairs, mode):
    return [(source, destination, plan_one(source, destination, mode)) for source, destination in pairs]


def plan_one(source, destination, mode):
    if not source.is_file():
        raise ValueError(f"Source file is missing or unreadable: {source}")
    current = entry_stat(destination)
    validate_destination(destination, current)
    same_source = destination.resolve() == source.resolve() and not destination.is_symlink()
    if same_source:
        return source_alias_action(destination, mode)
    if unchanged(source, destination, current, mode):
        return "no-op"
    return "replace" if current else "create"


def entry_stat(destination):
    try:
        return destination.lstat()
    except FileNotFoundError:
        return None


def validate_destination(destination, current):
    accepted = current is None or stat.S_ISREG(current.st_mode) or stat.S_ISLNK(current.st_mode)
    if not accepted:
        raise ValueError(f"Destination is not a regular file or symlink: {destination}")


def source_alias_action(destination, mode):
    if mode == "copy":
        return "no-op"
    raise ValueError(f"Cannot replace the source file with a symlink to itself: {destination}")


def unchanged(source, destination, current, mode):
    if mode == "symlink":
        return destination.is_symlink() and destination.resolve() == source.resolve()
    return bool(current and stat.S_ISREG(current.st_mode) and destination.read_bytes() == source.read_bytes())


def show_plan(actions, args):
    color = color_enabled(args.color)
    show_config_note(args.project)
    print(f"{'Applying' if args.apply else 'Preview only'} ({args.mode} mode):")
    for source, destination, action in actions:
        show_action(source, destination, action, args.mode)
        if args.diff:
            show_diff(source, destination, color)


def show_config_note(project):
    if project is None:
        codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
        config_path = codex_home / "config.toml"
    else:
        config_path = project.expanduser().resolve() / ".codex/config.toml"
    snippet = REPO / ".codex/config.merge.toml"
    print("IMPORTANT: config.merge.toml is not installed or merged automatically.")
    print(f"Review {snippet} and manually merge needed settings into {config_path}.")
    print("Existing Codex configuration is left untouched.\n")


def show_action(source, destination, action, mode):
    target = f" -> {source}" if mode == "symlink" else ""
    print(f"{action.upper()}: {destination}{target}")


def show_diff(source, destination, color):
    before = read_lines(destination)
    after = read_lines(source)
    diff = list(difflib.unified_diff(before, after, fromfile=str(destination), tofile=str(source)))
    write_diff(diff, color)


def color_enabled(mode):
    if mode == "always":
        return True
    if mode == "never":
        return False
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


def read_lines(path):
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        text = ""
    return text.splitlines(keepends=True)


def write_diff(diff, color):
    if not diff:
        print("  No effective content changes.")
        return
    for line in diff:
        code = color_code(line, color)
        output = line if line.endswith("\n") else line + "\n"
        sys.stdout.write(f"{code}{output}\033[0m" if code else output)


def color_code(line, enabled):
    if not enabled:
        return ""
    styles = (
        ("---", "\033[1m"),
        ("+++", "\033[1m"),
        ("@@", "\033[36m"),
        ("+", "\033[32m"),
        ("-", "\033[31m"),
    )
    for prefix, code in styles:
        if line.startswith(prefix):
            return code
    return ""


def apply_actions(actions, mode):
    for source, destination, action in actions:
        if action != "no-op":
            apply_one(source, destination, mode)


def apply_one(source, destination, mode):
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".model-router-", dir=destination.parent)
    temp_path = Path(temporary)
    try:
        prepare_temp(fd, temp_path, source, mode)
        os.replace(temp_path, destination)
    finally:
        temp_path.unlink(missing_ok=True)


def prepare_temp(fd, temp_path, source, mode):
    if mode == "symlink":
        os.close(fd)
        temp_path.unlink()
        temp_path.symlink_to(source)
        return
    with os.fdopen(fd, "wb") as output:
        output.write(source.read_bytes())
    temp_path.chmod(source.stat().st_mode & 0o777)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        sys.exit(1)
