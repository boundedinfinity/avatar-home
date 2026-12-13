#!/usr/bin/env python3
"""Audit canonical-go against canonical-entities/docs.

Reports, for every model spec:
  STALE    a Go file exists but still names the deleted domain-model tree
  MISSING  no Go file exists (checks path variants)
  CURRENT  a Go file exists and names canonical-entities
Also lists Go files that have no matching spec (candidates for deletion).

Usage:
  python3 audit-spec-coverage.py [--docs DIR] [--go DIR]

Defaults are found from the current directory: walk up to the checkout (a
directory holding go.mod or .git), then use its sibling
../canonical-entities/docs and lang/go/canonical (lang/go when the canonical/
tree is absent). Override with --docs DIR and --go DIR.
"""

import argparse
import os
import sys

SKIP_DIRS = {"global-notes", "adr"}
HELPER_PACKAGES = {"id", "validation", "query", "resolver", "database"}


def find_repo():
    path = os.getcwd()

    while True:
        if os.path.exists(os.path.join(path, "go.mod")) or os.path.isdir(
            os.path.join(path, ".git")
        ):
            return path

        parent = os.path.dirname(path)

        if parent == path:
            return os.getcwd()

        path = parent


def parse_args():
    repo = find_repo()
    default_docs = os.path.join(repo, "..", "canonical-entities", "docs")
    go_root = os.path.join(repo, "lang", "go")
    canonical = os.path.join(go_root, "canonical")
    default_go = canonical if os.path.isdir(canonical) else go_root
    p = argparse.ArgumentParser()
    p.add_argument("--docs", default=default_docs)
    p.add_argument("--go", default=default_go)
    return p.parse_args()


def spec_files(docs_root):
    for dirpath, _, files in os.walk(docs_root):
        for name in files:
            if not name.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), docs_root)
            first = rel.split(os.sep, 1)[0]
            if first in SKIP_DIRS or rel == "domain-model.md":
                continue
            yield rel


def candidates(go_root, rel):
    base = rel[:-3]
    path, _, name = base.rpartition("/")
    out = [os.path.join(go_root, base + ".go")]
    if path:
        out.append(os.path.join(go_root, path, name, name + ".go"))
    if path.startswith("specifications"):
        singular = "specification" + path[len("specifications"):]
        out.append(os.path.join(go_root, singular, name + ".go"))
        out.append(os.path.join(go_root, singular, name, name + ".go"))
    return out


def main():
    args = parse_args()
    docs_root = os.path.abspath(args.docs)
    go_root = os.path.abspath(args.go)

    if not os.path.isdir(docs_root):
        sys.exit(f"docs directory not found: {docs_root}")

    stale, missing, current = [], [], []
    doc_bases = set()

    for rel in sorted(spec_files(docs_root)):
        doc_bases.add(rel[:-3])
        found = next((c for c in candidates(go_root, rel) if os.path.exists(c)), None)
        if not found:
            missing.append(rel)
            continue
        with open(found, encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        entry = (rel, os.path.relpath(found, go_root))
        (stale if "domain-model" in src else current).append(entry)

    orphans = []
    for dirpath, _, files in os.walk(go_root):
        for name in files:
            if not name.endswith(".go") or name.endswith("_test.go"):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, go_root)
            if rel.split(os.sep, 1)[0] in HELPER_PACKAGES:
                continue
            base = rel[:-3]
            variants = {base}
            if base.startswith("specification/"):
                variants.add("specifications/" + base[len("specification/"):])
            parts = base.rsplit("/", 1)
            if len(parts) == 2 and parts[1] == os.path.basename(os.path.dirname(base)):
                variants.add(os.path.dirname(base))
            if not variants & doc_bases:
                orphans.append(rel)

    print(f"STALE (domain-model): {len(stale)}")
    for rel, go in stale:
        print(f"  {rel} -> {go}")
    print(f"\nMISSING: {len(missing)}")
    for rel in missing:
        print(f"  {rel}")
    print(f"\nCURRENT: {len(current)}")
    print(f"\nGo files with no matching spec: {len(orphans)}")
    for rel in sorted(orphans):
        print(f"  {rel}")


if __name__ == "__main__":
    main()
