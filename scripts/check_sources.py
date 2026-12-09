#!/usr/bin/env python3
"""Checks that every provider's policies say where they come from.

For each providers/<provider>.yaml there must be:
  - sources/<provider>.yaml with one record for every policy id, and none
    for ids the provider file doesn't have;
  - guidelines/<provider>.md, whose links are https or point at files in
    this repo.

A sources file or guidelines page is also checked on its own, so a provider
that only has guidelines so far is checked too. The structure of a sources
file is checked by sources.schema.json; this script checks what a schema
can't: that the files agree with each other, and that review dates are real
and not stale.

Usage: check_sources.py [--format text|github] [--root DIR]
Exits 1 when it finds an error. Warnings don't fail the check.
"""

import argparse
import datetime
import os
import re
import sys

import yaml

STALE_AFTER_DAYS = 365
PROVIDER = re.compile(r"^[a-z0-9]+([._-][a-z0-9]+)*$")
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


class Report:
    def __init__(self, fmt):
        self.fmt = fmt
        self.errors = 0
        self.warnings = 0

    def _emit(self, level, path, message):
        if self.fmt == "github":
            # Workflow commands end at a newline, so keep each on one line.
            message = message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::{level} file={path}::{message}")
        else:
            print(f"{path}: {level}: {message}")

    def error(self, path, message):
        self.errors += 1
        self._emit("error", path, message)

    def warning(self, path, message):
        self.warnings += 1
        self._emit("warning", path, message)


def load_yaml(path, report):
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as e:
        report.error(path, f"can't be read as YAML: {e}")
        return None


def names(directory, suffix):
    if not os.path.isdir(directory):
        return set()
    return {f[: -len(suffix)] for f in os.listdir(directory) if f.endswith(suffix)}


def check_sources_file(root, provider, policy_ids, report, today):
    path = os.path.join("sources", f"{provider}.yaml")
    data = load_yaml(os.path.join(root, path), report)
    if not isinstance(data, dict):
        if data is not None:
            report.error(path, "must be a mapping with provider, reviewed_at and policies")
        return

    if data.get("provider") != provider:
        report.error(path, f'provider is "{data.get("provider")}" but the file is named {provider}.yaml')

    reviewed = data.get("reviewed_at")
    try:
        day = datetime.date.fromisoformat(str(reviewed))
    except ValueError:
        report.error(path, f'reviewed_at "{reviewed}" isn\'t a date written as YYYY-MM-DD')
    else:
        if day > today:
            report.error(path, f"reviewed_at {day} is in the future")
        elif (today - day).days > STALE_AFTER_DAYS:
            report.warning(path, f"the sources were last reviewed on {day}, over a year ago - check them against the provider's current docs and update reviewed_at")

    records = data.get("policies")
    if not isinstance(records, dict):
        report.error(path, "policies must map each policy id to its record")
        return

    if policy_ids is None:
        report.error(path, f"there is no providers/{provider}.yaml, so these records belong to no policy - delete the file or add the policies")
        return

    for pid in sorted(policy_ids - set(records)):
        report.error(path, f'policy "{pid}" in providers/{provider}.yaml has no record here - say where it comes from (see SOURCES.md)')
    for pid in sorted(set(records) - policy_ids):
        report.error(path, f'"{pid}" isn\'t a policy in providers/{provider}.yaml - remove the record or fix the id')

    for pid, rec in sorted(records.items()):
        if not isinstance(rec, dict):
            continue
        authority = rec.get("authority")
        evidence = rec.get("evidence") or []
        if authority in ("provider_requirement", "provider_recommendation") and not evidence:
            report.error(path, f'policy "{pid}" is marked {authority}, so it needs evidence from the provider\'s own docs')
        if authority == "swytchcode_default" and not evidence and not rec.get("note"):
            report.warning(path, f'policy "{pid}" has no evidence and no note - add the provider page that backs its why, or a note saying why there is none')


def check_guidelines(root, provider, report):
    path = os.path.join("guidelines", f"{provider}.md")
    try:
        with open(os.path.join(root, path), encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        report.error(path, f"can't be read: {e}")
        return
    if not text.strip():
        report.error(path, "is empty")
        return
    if not text.lstrip().startswith("# "):
        report.error(path, "must start with a level-one heading naming the provider")
    if not re.search(r"^## Sources\s*$", text, re.M):
        report.error(path, 'needs a "## Sources" section listing the provider pages it is based on')
    for target in LINK.findall(text):
        if target.startswith("https://") or target.startswith("#") or target.startswith("mailto:"):
            continue
        if target.startswith("http://"):
            report.error(path, f"link {target} must use https")
            continue
        local = os.path.normpath(os.path.join(root, "guidelines", target.split("#", 1)[0]))
        if not os.path.exists(local):
            report.error(path, f"link {target} points at a file that doesn't exist")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--format", choices=["text", "github"], default="text")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    report = Report(args.format)
    today = datetime.date.today()
    root = args.root

    providers = names(os.path.join(root, "providers"), ".yaml")
    sources = names(os.path.join(root, "sources"), ".yaml")
    guidelines = names(os.path.join(root, "guidelines"), ".md")

    for name in sorted(providers | sources | guidelines):
        if not PROVIDER.match(name):
            report.error(name, "provider names are lowercase letters, digits, dots, hyphens and underscores")
            continue

        policy_ids = None
        if name in providers:
            path = os.path.join("providers", f"{name}.yaml")
            data = load_yaml(os.path.join(root, path), report)
            policies = data.get("policies") if isinstance(data, dict) else None
            policy_ids = {p.get("id") for p in policies or [] if isinstance(p, dict)}
            if name not in sources:
                report.error(path, f"has no sources/{name}.yaml saying where its policies come from (see SOURCES.md)")
            if name not in guidelines:
                report.error(path, f"has no guidelines/{name}.md with the provider's guidance that policies can't enforce")

        if name in sources:
            check_sources_file(root, name, policy_ids, report, today)
        if name in guidelines:
            check_guidelines(root, name, report)

    print(f"{len(providers)} provider file(s), {len(sources)} sources file(s), {len(guidelines)} guidelines page(s): "
          f"{report.errors} error(s), {report.warnings} warning(s)")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
