"""Check that the docs match the policy files.

The policy files themselves are checked by `swytchcode policy lint`. This
script checks the pages around them, so they can't drift apart:

1. Every policies/<provider>.yaml has a page guidelines/<provider>.md.
2. That page lists every policy in the file, and no policy that isn't in it.
   A policy is listed as a line starting with - **`<policy id>`**.
3. The root README shows the real counts: in the providers table, each
   file's policies and tests (example calls), as
   [<policies>](policies/<provider>.yaml) | <tests> |, and the totals in
   the policies-<n> and tests-<n> badges.
4. Links to files in this repo, in any .md file, point at files that exist.

Run it from the repo root: python scripts/check_docs.py
It needs PyYAML. It prints each problem and exits 1 if there are any.
"""

import os
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTED = re.compile(r"^- \*\*`([a-z0-9-]+)`\*\*", re.M)
LINK = re.compile(r"\]\(([^)\s]+)\)")

problems = []


def problem(path, message):
    rel = path.relative_to(ROOT)
    problems.append((rel, message))


readme = (ROOT / "README.md").read_text()
total_policies = total_tests = 0

for policy_file in sorted((ROOT / "policies").glob("*.yaml")):
    if policy_file.name == "specs.yaml":
        continue
    provider = policy_file.stem
    policies = yaml.safe_load(policy_file.read_text())["policies"]
    ids = [p["id"] for p in policies]
    tests = sum(len(p["examples"]) for p in policies)
    total_policies += len(ids)
    total_tests += tests

    page = ROOT / "guidelines" / f"{provider}.md"
    if not page.exists():
        problem(policy_file, f"has no guidelines page: add guidelines/{provider}.md")
    else:
        listed = LISTED.findall(page.read_text())
        for missing in sorted(set(ids) - set(listed)):
            problem(page, f"doesn't list the policy {missing}")
        for extra in sorted(set(listed) - set(ids)):
            problem(page, f"lists {extra}, which isn't in policies/{provider}.yaml")

    if f"[{len(ids)}](policies/{provider}.yaml) | {tests} |" not in readme:
        problem(ROOT / "README.md", f"the providers table should show {len(ids)} policies and {tests} tests for {provider}")

for badge in (f"policies-{total_policies}-", f"tests-{total_tests}-"):
    if badge not in readme:
        problem(ROOT / "README.md", f"a badge should read {badge.strip('-').replace('-', ' ')}")

for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.parts:
        continue
    for target in LINK.findall(md.read_text()):
        if re.match(r"[a-z]+:", target) or target.startswith("#"):
            continue  # a web link, or a heading on the same page
        if not (md.parent / target.split("#")[0]).exists():
            problem(md, f"links to {target}, which doesn't exist")

in_ci = os.getenv("GITHUB_ACTIONS") == "true"
for path, message in problems:
    print(f"::error file={path}::{message}" if in_ci else f"{path}: {message}")
print(f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
