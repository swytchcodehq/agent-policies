"""The READMEs agree with the machine-readable policies.

policies.yaml is the source of truth. These tests stop the pages around it
from saying something different.
"""

import re

import pytest

from engine import LABELS, PROVIDERS, ROOT, decide_all, load, provider_files

FILES = provider_files()
ROOT_README = (ROOT / "README.md").read_text()
BASES = {"Provider requirement", "Provider recommendation", "Project recommendation"}


def rows(text):
    """Table rows as lists of cells."""
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("| ")]


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_overview_lists_every_policy_with_its_action_and_basis(path):
    page = (path.parent / "README.md").read_text()
    overview = page.split("## Policy overview", 1)[1].split("\n## ", 1)[0]
    listed = {}
    for cells in rows(overview):
        m = re.match(r"\[.+\]\(#([a-z0-9-]+)\)", cells[0])
        if m:
            listed[m.group(1)] = cells
    policies = load(path)["policies"]
    assert sorted(listed) == sorted(p["id"] for p in policies), "the overview table must list exactly the file's policies"
    for p in policies:
        cells = listed[p["id"]]
        assert cells[1] == LABELS[p["action"]], f"{p['id']}: the overview says {cells[1]}"
        assert cells[3] in BASES, f"{p['id']}: basis must be one of {sorted(BASES)}"


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_every_policy_has_a_detail_section_with_its_action_and_basis(path):
    page = (path.parent / "README.md").read_text()
    for p in load(path)["policies"]:
        m = re.search(rf"^### `{re.escape(p['id'])}`\n\n\*\*(.+?)\.\*\*(.*?)(?=^### |^## |\Z)", page, re.M | re.S)
        assert m, f"no section ### `{p['id']}`"
        assert m.group(1) == LABELS[p["action"]], f"{p['id']}: the section says {m.group(1)}"
        assert re.search(r"\*\*Basis:\*\* (" + "|".join(BASES) + r")\.", m.group(2)), f"{p['id']}: no basis"
        for match in p["match"]:
            assert f"`{match['method']} {match['path']}`" in m.group(2), f"{p['id']}: doesn't list {match['method']} {match['path']}"


def test_root_readme_shows_the_right_counts():
    for path in FILES:
        n = len(load(path)["policies"])
        row = next((r for r in rows(ROOT_README) if f"(providers/{path.parent.name}/)" in r[0] and len(r) == 4), None)
        assert row and row[2] == str(n) and row[3] == "Available", f"{path.parent.name}: the providers table should show {n} and Available"
    policies = sum(len(load(f)["policies"]) for f in FILES)
    examples = sum(len(p["examples"]) for f in FILES for p in load(f)["policies"])
    assert f"policies-{policies}-" in ROOT_README, f"the policies badge should say {policies}"
    assert f"examples-{examples}-" in ROOT_README, f"the examples badge should say {examples}"


def test_root_readme_lists_every_provider_folder_and_only_available_ones_as_available():
    for folder in sorted(p for p in PROVIDERS.iterdir() if p.is_dir()):
        row = next((r for r in rows(ROOT_README) if f"(providers/{folder.name}/)" in r[0] and len(r) == 4), None)
        assert row, f"providers/{folder.name} isn't in the README's providers table"
        assert (row[3] == "Available") == (folder / "policies.yaml").exists()
        assert (folder / "README.md").exists()


def test_root_readme_examples_are_what_the_policies_do():
    found = 0
    for cells in rows(ROOT_README):
        call = re.search(r"`((?:GET|POST|PUT|PATCH|DELETE) [^`]+)`", cells[1]) if len(cells) == 3 else None
        folder = re.search(r"\(providers/([a-z0-9-]+)/\)", cells[0])
        if not (call and folder):
            continue
        found += 1
        expect = {v: k for k, v in LABELS.items()} | {"Allow": "allowed"}
        policies = load(PROVIDERS / folder.group(1) / "policies.yaml")["policies"]
        assert decide_all(policies, call.group(1)) == expect[cells[2]], call.group(1)
    assert found, "no example rows found in the README"


MARKDOWN = [p for p in ROOT.rglob("*.md") if not {".git", ".spec-cache"} & set(p.parts)]


@pytest.mark.parametrize("md", MARKDOWN, ids=lambda p: str(p.relative_to(ROOT)))
def test_links_to_files_in_this_repo_work(md):
    broken = [
        target for target in re.findall(r"\]\(([^)\s]+)\)", md.read_text())
        if not re.match(r"[a-z]+:", target) and not target.startswith("#")
        and not (md.parent / target.split("#")[0]).exists()
    ]
    assert not broken, f"links to files that don't exist: {broken}"
