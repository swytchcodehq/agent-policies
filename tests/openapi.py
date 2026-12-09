"""Reading a provider's pinned OpenAPI 3 spec: its paths, methods and request fields.

Specs are pinned in tests/specs.yaml by URL and sha256. Each is downloaded
once into .spec-cache/ and refused if its sha256 doesn't match.
"""

import hashlib
import json
import os
import pathlib
import re
import urllib.request

import yaml

from engine import ROOT

CACHE = pathlib.Path(os.getenv("SPEC_CACHE", ROOT / ".spec-cache"))


def pinned():
    return yaml.safe_load((ROOT / "tests" / "specs.yaml").read_text()) or {}


def fetch(provider):
    pin = pinned()[provider]
    path = CACHE / f"{provider}-{pin['sha256'][:12]}"
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(pin["url"], timeout=120) as r:
            path.write_bytes(r.read())
    data = path.read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if got != pin["sha256"]:
        path.unlink()
        raise AssertionError(f"{pin['url']} has sha256 {got}, not the pinned {pin['sha256']}")
    return Spec(data)


class Spec:
    def __init__(self, data):
        loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
        self.doc = json.loads(data) if data.lstrip()[:1] == b"{" else yaml.load(data, Loader=loader)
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
