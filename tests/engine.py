"""A small reference evaluator for the policy format, and helpers the tests share.

It applies a policy to one API call the way schema/README.md describes, so the
tests can check every example without any particular runtime. It is a
reference for reading the format, not an enforcement engine.
"""

import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROVIDERS = ROOT / "providers"

ACTIONS = ("log", "require_approval", "deny")  # weakest to strongest
LABELS = {"deny": "Deny", "require_approval": "Require approval", "log": "Log"}


def provider_files():
    """Every providers/<provider>/policies.yaml, sorted by provider."""
    return sorted(PROVIDERS.glob("*/policies.yaml"))


def load(path):
    return yaml.safe_load(pathlib.Path(path).read_text())


def path_regex(path):
    """A policy path as a regex: each {param} is exactly one path segment."""
    parts = re.split(r"(\{[^}/]+\})", path)
    return re.compile("^" + "".join("[^/]+" if p.startswith("{") else re.escape(p) for p in parts) + "$")


def split_call(call):
    """'POST /v1/refunds?x=1' -> ('POST', '/v1/refunds'), without query string or trailing slash."""
    method, _, path = call.partition(" ")
    path = path.split("?", 1)[0]
    if len(path) > 1:
        path = path.rstrip("/")
    return method, path


def matches(policy, method, path):
    return any(m["method"] == method and path_regex(m["path"]).match(path) for m in policy["match"])


def field_values(body, field):
    """The values at a field path in a body. Dots go into objects, [*] into each list item."""
    values = [body]
    for seg in re.findall(r"\[\*\]|[^.\[\]]+", field):
        nxt = []
        for v in values:
            if seg == "[*]":
                nxt.extend(v if isinstance(v, list) else [])
            elif isinstance(v, dict) and seg in v:
                nxt.append(v[seg])
        values = nxt
    return values


def _number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _same(a, b):
    """Equal, comparing text without case and numbers sent as text as numbers."""
    na, nb = _number(a), _number(b)
    if na is not None and nb is not None:
        return na == nb
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b or str(a).lower() == str(b).lower()
    return str(a).lower() == str(b).lower()


def condition_holds(cond, body):
    op, want = cond["op"], cond["value"]
    for got in field_values(body or {}, cond["field"]):
        if op == "eq" and _same(got, want):
            return True
        if op == "neq" and not _same(got, want):
            return True
        if op == "in" and any(_same(got, w) for w in want):
            return True
        if op == "not_in" and not any(_same(got, w) for w in want):
            return True
        g, w = _number(got), _number(want)
        if g is not None and w is not None and {"gt": g > w, "gte": g >= w, "lt": g < w, "lte": g <= w}.get(op):
            return True
    return False


_UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def seconds(window):
    return int(window[:-1]) * _UNITS[window[-1]]


def _limit_passed(policy, method, path, body, before):
    """Whether this call takes the total over the window past max.

    Earlier calls count when they went to the same method and path and share
    this call's values for the policy's eq and in fields.
    """
    limit = policy["limit"]
    keys = [c["field"] for c in policy.get("when", []) if c["op"] in ("eq", "in")]

    def amount(b):
        if "sum" not in limit:
            return 1
        return sum(_number(v) or 0 for v in field_values(b or {}, limit["sum"]))

    def key(b):
        return [[str(v).lower() for v in field_values(b or {}, k)] for k in keys]

    total = amount(body)
    for earlier in before or []:
        m, p = split_call(earlier["call"])
        ago = seconds(earlier.get("ago", "1s"))
        if (m, p) == (method, path) and ago < seconds(limit["window"]) and key(earlier.get("body")) == key(body):
            total += amount(earlier.get("body")) * earlier.get("times", 1)
    return total > limit["max"]


def decide(policy, call, body=None, before=None):
    """What one policy does to a call: its action, or 'allowed'."""
    method, path = split_call(call)
    if not matches(policy, method, path):
        return "allowed"
    if not all(condition_holds(c, body) for c in policy.get("when", [])):
        return "allowed"
    if "limit" in policy and not _limit_passed(policy, method, path, body, before):
        return "allowed"
    return policy["action"]


def decide_all(policies, call, body=None, before=None):
    """What a whole file does to a call: the strictest action of any policy that catches it."""
    results = [decide(p, call, body, before) for p in policies]
    caught = [r for r in results if r != "allowed"]
    return max(caught, key=ACTIONS.index) if caught else "allowed"
