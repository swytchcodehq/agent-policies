"""Find policies a change makes weaker than they are on a base git ref.

    python scripts/check_weakening.py origin/main [--allow]

A policy is weaker when it:
- is removed (or its provider's whole file is),
- gets a milder action (deny > require_approval > log),
- stops covering a method and path it covered,
- gets a new condition, or a condition that catches fewer values
  (a higher gt, a lower lt, a shorter in list),
- gets a limit it didn't have, a higher limit max, a shorter window,
  or a limit that adds up another field.

CI runs this on every pull request. A weaker policy fails the check unless a
maintainer adds the `weakening` label, which passes --allow: the findings are
then printed as warnings.
"""

import os
import subprocess
import sys

import yaml

STRENGTH = {"log": 0, "require_approval": 1, "deny": 2}
UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def files_at(ref):
    """{provider: file text} for every providers/<provider>/policies.yaml at a git ref."""
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, "providers/"],
                         capture_output=True, text=True, check=True).stdout.split()
    return {
        name.split("/")[1]: subprocess.run(["git", "show", f"{ref}:{name}"],
                                           capture_output=True, text=True, check=True).stdout
        for name in out if name.endswith("/policies.yaml") and name.count("/") == 2
    }


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def covers_at_least(op, old, cur):
    """Whether "field op cur" matches every value "field op old" did."""
    if op in ("gt", "gte"):
        return None not in (number(old), number(cur)) and number(cur) <= number(old)
    if op in ("lt", "lte"):
        return None not in (number(old), number(cur)) and number(cur) >= number(old)
    lower = lambda xs: {str(x).lower() for x in xs}  # noqa: E731
    if op == "in":
        return lower(old) <= lower(cur)
    if op == "not_in":
        return lower(cur) <= lower(old)
    return str(old).lower() == str(cur).lower()


def weakenings(old_file, new_file):
    found = []
    new = {p["id"]: p for p in (new_file or {}).get("policies", [])}
    for old in old_file.get("policies", []):
        pid = old["id"]
        cur = new.get(pid)
        if cur is None:
            found.append(f"{pid}: it was removed")
            continue
        if STRENGTH[cur["action"]] < STRENGTH[old["action"]]:
            found.append(f"{pid}: its action went from {old['action']} to {cur['action']}")
        have = {(m["method"], m["path"]) for m in cur["match"]}
        for m in old["match"]:
            if (m["method"], m["path"]) not in have:
                found.append(f"{pid}: it no longer covers {m['method']} {m['path']}")
        before = {(c["field"], c["op"]): c["value"] for c in old.get("when", [])}
        for c in cur.get("when", []):
            key = (c["field"], c["op"])
            if key not in before:
                found.append(f"{pid}: it has a new condition ({c['field']} {c['op']} {c['value']}), so it catches fewer calls")
            elif not covers_at_least(c["op"], before[key], c["value"]):
                found.append(f"{pid}: its condition {c['field']} {c['op']} went from {before[key]} to {c['value']}")
        ol, cl = old.get("limit"), cur.get("limit")
        if cl and not ol:
            found.append(f"{pid}: it now has a limit, so it only acts once a total is passed")
        elif ol and cl:
            if cl["max"] > ol["max"]:
                found.append(f"{pid}: its limit max went up from {ol['max']} to {cl['max']}")
            if cl.get("sum") != ol.get("sum"):
                found.append(f"{pid}: its limit now adds up {cl.get('sum')} instead of {ol.get('sum')}")
            secs = lambda w: int(w[:-1]) * UNITS[w[-1]]  # noqa: E731
            if secs(cl["window"]) < secs(ol["window"]):
                found.append(f"{pid}: its limit window went down from {ol['window']} to {cl['window']}")
    return found


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    base_ref, allow = sys.argv[1], "--allow" in sys.argv[2:]
    base = files_at(base_ref)
    in_ci = os.getenv("GITHUB_ACTIONS") == "true"
    count = 0
    for provider, text in sorted(base.items()):
        path = f"providers/{provider}/policies.yaml"
        new = yaml.safe_load(open(path).read()) if os.path.exists(path) else None
        for w in weakenings(yaml.safe_load(text), new):
            count += 1
            level = "warning" if allow else "error"
            print(f"::{level} file={path}::{w}" if in_ci else f"{path}: {level}: {w}")
    print(f"{count} weaker polic{'y' if count == 1 else 'ies'}" + (" (allowed by the weakening label)" if allow and count else ""))
    sys.exit(1 if count and not allow else 0)


if __name__ == "__main__":
    main()
