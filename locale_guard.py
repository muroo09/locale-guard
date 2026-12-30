#!/usr/bin/env python3
"""Locale Guard — dependency-free JSON translation catalog auditor.

Exit codes: 0 clean, 1 translation differences, 2 input/usage error.
Reference placeholders use {name} or {name} with dotted/hyphenated names.
Double braces {{name}} are treated as escaped literal braces.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

TOKEN = re.compile(r"(?<!\{)\{([A-Za-z_][\w.-]*|\d+)\}(?!\})", re.ASCII)


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def read_catalog(path):
    with Path(path).open(encoding="utf-8-sig") as stream:
        data = json.load(stream, object_pairs_hook=reject_duplicates)
    if not isinstance(data, dict):
        raise ValueError("catalog root must be an object")
    return data


def pointer(parts):
    return "/" + "/".join(str(part).replace("~", "~0").replace("/", "~1") for part in parts) if parts else ""


def audit(reference, target, *, warn_identical=False):
    findings = []

    def add(kind, path, **details):
        findings.append({"kind": kind, "path": pointer(path), **details})

    def walk(a, b, path=()):
        if type(a) != type(b):
            add("type_mismatch", path, expected=type(a).__name__, actual=type(b).__name__)
        elif isinstance(a, dict):
            for key in sorted(a.keys() - b.keys()):
                add("missing_key", path + (key,))
            for key in sorted(b.keys() - a.keys()):
                add("extra_key", path + (key,))
            for key in sorted(a.keys() & b.keys()):
                walk(a[key], b[key], path + (key,))
        elif isinstance(a, list):
            if len(a) != len(b):
                add("array_length", path, expected=len(a), actual=len(b))
            for index, (left, right) in enumerate(zip(a, b)):
                walk(left, right, path + (index,))
        elif isinstance(a, str):
            if a.strip() and not b.strip():
                add("empty_translation", path)
            wanted, supplied = Counter(TOKEN.findall(a)), Counter(TOKEN.findall(b))
            if wanted != supplied:
                add("placeholder_mismatch", path, missing=dict(wanted - supplied), extra=dict(supplied - wanted))
            if warn_identical and a.strip() and a == b:
                add("identical_text", path)
        elif a != b:
            add("value_mismatch", path, expected=a, actual=b)

    walk(reference, target)
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit JSON locale catalogs against a reference.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("targets", type=Path, nargs="+")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--warn-identical", action="store_true", help="Flag identical non-empty translations for review")
    args = parser.parse_args(argv)
    try:
        reference = read_catalog(args.reference)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"{args.reference}: {exc}", file=sys.stderr)
        return 2
    reports = []
    invalid = False
    for target in args.targets:
        try:
            findings = audit(reference, read_catalog(target), warn_identical=args.warn_identical)
            reports.append({"file": str(target), "findings": findings})
        except (OSError, ValueError, RecursionError) as exc:
            invalid = True
            reports.append({"file": str(target), "error": str(exc)})
    if args.format == "json":
        print(json.dumps({"reference": str(args.reference), "reports": reports}, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            print(report["file"])
            if "error" in report:
                print(f"  input error: {report['error']}")
                continue
            if not report["findings"]:
                print("  OK")
            for finding in report["findings"]:
                details = {k: v for k, v in finding.items() if k not in ("kind", "path")}
                print(f"  {finding['kind']} {finding['path'] or '/'} {json.dumps(details, ensure_ascii=False)}")
    return 2 if invalid else int(any(report.get("findings") for report in reports))


if __name__ == "__main__":
    sys.exit(main())
