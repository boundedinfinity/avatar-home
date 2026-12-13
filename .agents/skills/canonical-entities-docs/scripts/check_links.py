#!/usr/bin/env python3
"""Audit markdown links, line endings and BOMs under docs/.

Usage: python3 check_links.py [repo-root]

Resolves root-anchored links (/docs/...) against the repo root and relative
links against the containing file. Exits 1 when a link target is missing or a
file is not LF-terminated or starts with a BOM.
"""

import os
import re
import sys

LINK = re.compile(r"\]\(([^)\s]+\.(?:md|json))\)")


def main() -> int:
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    missing, encoding = [], []
    for base, _, files in os.walk(os.path.join(root, "docs")):
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            path = os.path.join(base, name)
            raw = open(path, "rb").read()
            if raw.startswith(b"\xef\xbb\xbf") or not raw.endswith(b"\n") or b"\r\n" in raw:
                encoding.append(path)
            for target in LINK.findall(raw.decode("utf-8")):
                if target.startswith("http"):
                    continue
                if target.startswith("/"):
                    resolved = os.path.join(root, target.lstrip("/"))
                else:
                    resolved = os.path.join(base, target)
                if not os.path.isfile(resolved):
                    print(f"MISSING {target}  in {os.path.relpath(path, root)}")
                    missing.append((path, target))
    for path in encoding:
        print(f"ENCODING {os.path.relpath(path, root)} (want LF, no BOM, final newline)")
    print(f"checked docs under {root}")
    return 1 if missing or encoding else 0


if __name__ == "__main__":
    raise SystemExit(main())
