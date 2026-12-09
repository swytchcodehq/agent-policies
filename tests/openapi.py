"""Reading a provider's pinned OpenAPI 3 spec: its paths, methods and request fields.

Specs are pinned in tests/specs.yaml by URL and sha256. Each is downloaded
once into .spec-cache/ and refused if its sha256 doesn't match. A provider
whose API is published as several specs pins each one, and a call has to be in
one of them.
"""

import gzip
import hashlib
import json
import os
import pathlib
import re
import time
import urllib.error
import urllib.request

import yaml

from engine import ROOT

CACHE = pathlib.Path(os.getenv("SPEC_CACHE", ROOT / ".spec-cache"))


def pinned():
    return yaml.safe_load((ROOT / "tests" / "specs.yaml").read_text()) or {}


def pins(provider):
    """A provider's pinned specs: one entry, or each entry under specs."""
    entry = pinned().get(provider) or {}
    return entry["specs"] if "specs" in entry else [entry]


def download(pin, name):
    path = CACHE / f"{name}-{pin['sha256'][:12]}"
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_get(pin["url"]))
    data = path.read_bytes()
    # Some hosts send the file gzip-encoded whether or not it was asked for.
    # The sha256 is of the file itself, so every HTTP client gets the same one.
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    got = hashlib.sha256(data).hexdigest()
    if got != pin["sha256"]:
        path.unlink()
        raise AssertionError(f"{pin['url']} has sha256 {got}, not the pinned {pin['sha256']}")
    return Spec(data)


def _get(url, tries=4):
    """The body at url. Hosts such as the Wayback Machine sometimes refuse a
    connection or answer 429 or 5xx for a while, so wait and try again."""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
            code = getattr(err, "code", None)
            if attempt == tries - 1 or (code is not None and code != 429 and code < 500):
                raise
            time.sleep(10 * 2**attempt)


def fetch(provider):
    found = pins(provider)
    return Specs([download(pin, provider if len(found) == 1 else f"{provider}-{i}") for i, pin in enumerate(found)])


class Specs:
    """Several specs read as one: a call is known if any of them has it."""

    def __init__(self, specs):
        self.specs = specs

    def methods(self, path):
        return set().union(*(s.methods(path) for s in self.specs))

    def field(self, method, path, field):
        """The field in the first spec that has the call, or None."""
        for s in self.specs:
            if method in s.methods(path):
                return s.field(method, path, field)
        return None


class _Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """Safe YAML, reading a bare = as the text "=", as YAML 1.2 does."""


_Loader.add_constructor("tag:yaml.org,2002:value", lambda loader, node: loader.construct_scalar(node))


class Spec:
    def __init__(self, data):
        self.doc = json.loads(data) if data.lstrip()[:1] == b"{" else yaml.load(data, Loader=_Loader)
        assert str(self.doc.get("openapi", "")).startswith("3"), "only OpenAPI 3 specs can be read"
        self.paths = self.doc.get("paths", {})

    def deref(self, node, depth=0):
        """Follow local $refs such as #/components/schemas/X."""
        while isinstance(node, dict) and isinstance(node.get("$ref"), str) and depth < 50:
            target = self.doc
            for part in node["$ref"].lstrip("#/").split("/"):
                target = target.get(part.replace("~1", "/").replace("~0", "~"), {}) if isinstance(target, dict) else {}
            node, depth = target, depth + 1
        return node

    def methods(self, path):
        item = self.deref(self.paths.get(path, {}))
        return {m.upper() for m in ("get", "post", "put", "patch", "delete") if isinstance(item.get(m), dict)}

    def variants(self, node, depth=0, seen=None):
        """A schema and every schema it combines with allOf, anyOf and oneOf."""
        seen = set() if seen is None else seen
        node = self.deref(node)
        if not isinstance(node, dict) or depth > 20 or id(node) in seen:
            return []
        seen.add(id(node))
        out = [node]
        for k in ("allOf", "anyOf", "oneOf"):
            for sub in node.get(k, []):
                out += self.variants(sub, depth + 1, seen)
        return out

    def body_schema(self, op):
        content = self.deref(op.get("requestBody", {})).get("content", {})
        for ct in ("application/json", "application/x-www-form-urlencoded", "multipart/form-data"):
            if content.get(ct, {}).get("schema") is not None:
                return content[ct]["schema"]
        for ct, c in content.items():
            if "json" in ct and c.get("schema") is not None:
                return c["schema"]
        return None

    def walk(self, node, segs):
        if not segs:
            return node
        for n in self.variants(node):
            if segs[0] == "[*]":
                if "items" in n:
                    found = self.walk(n["items"], segs[1:])
                    if found is not None:
                        return found
                continue
            if segs[0] in n.get("properties", {}):
                found = self.walk(n["properties"][segs[0]], segs[1:])
                if found is not None:
                    return found
        return None

    def field(self, method, path, field):
        """The types and enum of a request field (body, or else a query parameter), or None."""
        item = self.deref(self.paths.get(path, {}))
        op = item.get(method.lower())
        if not isinstance(op, dict):
            return None
        body = self.body_schema(op)
        node = self.walk(body, re.findall(r"\[\*\]|[^.\[\]]+", field)) if body is not None else None
        if node is None and not re.search(r"[.\[]", field):
            for p in op.get("parameters", []) + item.get("parameters", []):
                p = self.deref(p)
                if p.get("name") == field and p.get("in") == "query":
                    node = p.get("schema", {})
        if node is None:
            return None
        types, enum = set(), []
        for v in self.variants(node):
            t = v.get("type")
            types |= {t} if isinstance(t, str) else {x for x in t or [] if x != "null"}
            enum += v.get("enum", [])
        return types, enum
