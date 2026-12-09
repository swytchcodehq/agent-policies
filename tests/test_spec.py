"""Every call a policy names exists in the provider's pinned OpenAPI spec.

This is what keeps a policy from silently covering nothing: a misspelt path,
a wrong method or a body field the API doesn't have would never match a
real call.
"""

import functools

import pytest

from engine import load, provider_files
from openapi import fetch, pins

FILES = provider_files()


@functools.lru_cache(maxsize=None)
def spec(provider):
    return fetch(provider)


def _fits(value, types):
    if not types:
        return True
    if isinstance(value, bool):
        return bool(types & {"boolean", "string"})
    if isinstance(value, (int, float)):
        return bool(types & {"integer", "number", "string"})
    if "string" in types:
        return True
    try:
        float(value)
    except ValueError:
        return False
    return bool(types & {"integer", "number"})


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_provider_has_a_pinned_spec(path):
    found = pins(path.parent.name)
    assert all(pin.get("url") and pin.get("sha256") for pin in found), "a maintainer adds the provider's spec to tests/specs.yaml"


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_every_path_and_method_is_in_the_spec(path):
    s = spec(path.parent.name)
    missing = [
        f"{p['id']}: {m['method']} {m['path']}"
        for p in load(path)["policies"]
        for m in p["match"]
        if m["method"] not in s.methods(m["path"])
    ]
    assert not missing, "not in the spec (copy paths exactly, {param} names included):\n" + "\n".join(missing)


@pytest.mark.parametrize("path", FILES, ids=lambda f: f.parent.name)
def test_every_field_is_in_the_request_with_a_type_that_fits(path):
    s = spec(path.parent.name)
    problems = []
    for p in load(path)["policies"]:
        fields = [(c["field"], c["op"], c["value"]) for c in p.get("when", [])]
        if "sum" in p.get("limit", {}):
            fields.append((p["limit"]["sum"], "sum", 0))
        for m in p["match"]:
            for field, op, value in fields:
                found = s.field(m["method"], m["path"], field)
                where = f"{p['id']}: {m['method']} {m['path']} {field}"
                if found is None:
                    problems.append(f"{where}: no such request field")
                    continue
                types, enum = found
                if op in ("gt", "gte", "lt", "lte", "sum"):
                    if types and not types & {"integer", "number"}:
                        problems.append(f"{where}: is {sorted(types)}, not a number")
                    continue
                for v in value if isinstance(value, list) else [value]:
                    if not _fits(v, types):
                        problems.append(f"{where}: {v!r} can't be a {sorted(types)}")
                    elif enum and op in ("eq", "in") and str(v).lower() not in {str(e).lower() for e in enum}:
                        problems.append(f"{where}: {v!r} isn't one of the allowed values")
    assert not problems, "\n".join(problems)
