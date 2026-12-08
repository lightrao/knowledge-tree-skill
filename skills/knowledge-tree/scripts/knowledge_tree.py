#!/usr/bin/env python3
"""Browse and validate the local Markdown knowledge tree without changing it."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from unicodedata import normalize
from urllib.parse import unquote, urlsplit


# The skill may be installed under .agents/skills/ or symlinked. Read the
# caller's project, never a path inferred from the installed script.
NOTES_DIR = Path("notes")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
LINK = re.compile(
    r"(?<![!\\])\[[^\]\n]+\]\(\s*(?:<([^>]+)>|([^\s()]+))"
    r"(?:\s+\"[^\"]*\")?\s*\)"
)


@dataclass(frozen=True)
class NoteLink:
    line: int
    target: str


@dataclass(frozen=True)
class Note:
    text: str
    links: tuple[NoteLink, ...]


def markdown_links(text: str) -> tuple[NoteLink, ...]:
    links = []
    fence = ""
    for number, line in enumerate(text.splitlines(), start=1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
        for match in LINK.finditer(INLINE_CODE.sub("", line)):
            url = urlsplit(match[1] or match[2])
            if url.scheme or url.netloc or not url.path:
                continue
            target = unquote(url.path)
            if PurePosixPath(target).suffix.lower() == ".md":
                links.append(NoteLink(number, target))
    return tuple(links)


def read_notes(root: Path) -> dict[str, Note]:
    if root.is_symlink() or (root.exists() and not root.is_dir()):
        raise ValueError(f"Notes must be in a real directory, not a symbolic link: {root}")
    if not root.exists():
        return {}

    def on_walk_error(error: OSError) -> None:
        raise error

    notes = {}
    for directory, folders, names in os.walk(root, followlinks=False, onerror=on_walk_error):
        parent = Path(directory)
        folders[:] = [n for n in folders if not n.startswith(".") and not (parent / n).is_symlink()]
        for name in names:
            path = parent / name
            if name.startswith(".") or path.suffix.lower() != ".md" or path.is_symlink() or not path.is_file():
                continue
            relative = normalize("NFC", path.relative_to(root).as_posix())
            if relative in notes:
                raise ValueError(f"Two note paths normalize to the same name: {relative}")
            text = path.read_text(encoding="utf-8-sig")
            notes[relative] = Note(text, markdown_links(text))
    return dict(sorted(notes.items()))


def resolve_link(source: str, target: str) -> str | None:
    if target.startswith("/"):
        return None
    relative = normalize("NFC", posixpath.normpath(posixpath.join(posixpath.dirname(source), target)))
    return None if relative == ".." or relative.startswith("../") else relative


def is_index(path: str) -> bool:
    return PurePosixPath(path).name.casefold() == "index.md"


def tree_lines(notes: dict[str, Note]) -> list[str]:
    children = defaultdict(set)
    for name in notes:
        path = PurePosixPath(name)
        children[path.parent].add((path.name, False))
        for parent in path.parents:
            if parent != PurePosixPath("."):
                children[parent.parent].add((parent.name, True))

    lines = ["notes/"]

    def walk(parent: PurePosixPath, prefix: str) -> None:
        entries = sorted(children.get(parent, ()), key=lambda item: (not item[1], item[0]))
        for position, (name, directory) in enumerate(entries):
            last = position == len(entries) - 1
            label = name + "/" if directory else name + (" [index]" if is_index(name) else "")
            lines.append(prefix + ("└── " if last else "├── ") + label)
            if directory:
                walk(parent / name, prefix + ("    " if last else "│   "))

    walk(PurePosixPath("."), "")
    return lines


def search_notes(notes: dict[str, Note], terms: list[str]) -> list[str]:
    needles = [normalize("NFC", term).casefold() for term in terms]
    matches = []
    for path, note in notes.items():
        if is_index(path):
            continue
        haystack = normalize("NFC", f"{path}\n{note.text}").casefold()
        if all(needle in haystack for needle in needles):
            matches.append(path)
    return matches


def related_notes(notes: dict[str, Note], source: str) -> tuple[list[str], list[str]]:
    def targets(path: str) -> set[str]:
        return {
            target for link in notes[path].links
            if (target := resolve_link(path, link.target)) in notes
            and target != path and not is_index(target)
        }

    outgoing = sorted(targets(source))
    incoming = [path for path in notes if path != source and not is_index(path) and source in targets(path)]
    return outgoing, incoming


def link_errors(notes: dict[str, Note]) -> list[str]:
    errors = []
    for path, note in notes.items():
        for link in note.links:
            target = resolve_link(path, link.target)
            if target not in notes:
                why = "link leaves notes/" if target is None else "note not found"
                errors.append(f"notes/{path}:{link.line}: {why}: {link.target}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Browse, search, and check notes/ in the current project.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("tree", help="Show topic directories, indexes, and leaves")
    search = commands.add_parser("search", help="Find leaves matching all terms")
    search.add_argument("words", nargs="+", metavar="TERM")
    related = commands.add_parser("related", help="Show outgoing links and backlinks for a leaf")
    related.add_argument("note", help="Markdown path relative to notes/")
    commands.add_parser("check", help="Check local Markdown note links")
    args = parser.parse_args()
    try:
        notes = read_notes(NOTES_DIR)
    except (OSError, ValueError) as error:
        print(f"Cannot read knowledge tree: {error}", file=sys.stderr)
        return 2

    if args.command == "tree":
        print("\n".join(tree_lines(notes)) if notes else "No Markdown notes yet in notes/.")
    elif args.command == "search":
        matches = search_notes(notes, args.words)
        print("\n".join(f"notes/{path}" for path in matches) if matches else "No matching leaves.")
    elif args.command == "related":
        path = normalize("NFC", PurePosixPath(args.note).as_posix())
        if path not in notes or is_index(path):
            print(f"Leaf note not found: {args.note}", file=sys.stderr)
            return 2
        outgoing, incoming = related_notes(notes, path)
        for label, paths in (("Links to", outgoing), ("Linked from", incoming)):
            print(f"{label}:")
            print("\n".join(f"  notes/{value}" for value in paths) if paths else "  (none)")
    else:
        errors = link_errors(notes)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        print(f"Checked {len(notes)} Markdown files; no broken local note links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
