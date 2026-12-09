"""Each provider's policies: the file's shape, and what each policy does to real calls."""

import json

import jsonschema
import pytest

from engine import ROOT, decide, decide_all, load, provider_files, split_call

SCHEMA = json.loads((ROOT / "schema" / "policy.schema.json").read_text())

FILES = provider_files()
POLICIES = [(f.parent.name, p) for f in FILES for p in load(f)["policies"]]
EXAMPLES = [(prov, p, e) for prov, p in POLICIES for e in p["examples"]]


def pid(item):
    return f"{item[0]}/{item[1]['id']}"


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_file_follows_the_schema(path):
    jsonschema.validate(load(path), SCHEMA)


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_provider_field_matches_the_folder(path):
    assert load(path)["provider"] == path.parent.name


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_policy_ids_are_unique(path):
    ids = [p["id"] for p in load(path)["policies"]]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize(
    "provider,policy,example", EXAMPLES,
    ids=[f"{pv}/{p['id']}: {e['call']} -> {e['expect']}" for pv, p, e in EXAMPLES],
)
def test_example_gives_the_expected_result(provider, policy, example):
    got = decide(policy, example["call"], example.get("body"), example.get("before"))
    assert got == example["expect"]


@pytest.mark.parametrize("provider,policy", POLICIES, ids=[pid(x) for x in POLICIES])
def test_policy_has_a_caught_and_an_allowed_example(provider, policy):
    expects = {e["expect"] for e in policy["examples"]}
    assert policy["action"] in expects, "needs an example the policy catches"
    assert "allowed" in expects, "needs an example the policy lets through"


def _caught(policy):
    return [e for e in policy["examples"] if e["expect"] == policy["action"]]


@pytest.mark.parametrize("provider,policy", POLICIES, ids=[pid(x) for x in POLICIES])
def test_trailing_slash_or_query_string_does_not_get_around_it(provider, policy):
    for e in _caught(policy):
        method, path = split_call(e["call"])
        for variant in (f"{method} {path}/", f"{method} {path}?expand=1"):
            assert decide(policy, variant, e.get("body"), e.get("before")) == policy["action"], variant


@pytest.mark.parametrize("provider,policy", POLICIES, ids=[pid(x) for x in POLICIES])
def test_upper_case_text_does_not_get_around_it(provider, policy):
    def upper(v):
        if isinstance(v, str):
            return v.upper()
        if isinstance(v, dict):
            return {k: upper(x) for k, x in v.items()}
        if isinstance(v, list):
            return [upper(x) for x in v]
        return v

    for e in _caught(policy):
        assert decide(policy, e["call"], upper(e.get("body")), e.get("before")) == policy["action"]


@pytest.mark.parametrize("provider,policy", POLICIES, ids=[pid(x) for x in POLICIES])
def test_a_limit_is_not_on_a_path_with_a_param(provider, policy):
    # Each object would get its own total, so the limit would never be reached.
    if "limit" in policy:
        assert all("{" not in m["path"] for m in policy["match"])


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_whole_file_is_at_least_as_strict_as_each_example(path):
    # Another policy in the file may be stricter, never weaker.
    policies = load(path)["policies"]
    order = ["allowed", "log", "require_approval", "deny"]
    for p in policies:
        for e in p["examples"]:
            got = decide_all(policies, e["call"], e.get("body"), e.get("before"))
            assert order.index(got) >= order.index(e["expect"]), f"{p['id']}: {e['call']}"
