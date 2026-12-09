# Contributing

## Layout

```
providers/<provider>/README.md       The provider's page: policies, reasons, basis and sources
providers/<provider>/policies.yaml   The same policies, machine-readable (available providers only)
schema/README.md                     The policy format
schema/policy.schema.json            The format as a JSON Schema
tests/                               Tests, and the provider specs they check against (specs.yaml)
check_weakening.py                   Finds policies a pull request makes weaker
SKILL.md                             A skill that teaches an agent to follow the policies
```

## Changing or adding policies

1. Edit `providers/<provider>/policies.yaml`. The format is in [schema/README.md](schema/README.md). Copy paths and field names exactly from the provider's OpenAPI spec.
2. Give each policy at least one example call it catches and one it lets through. Make the allowed one close to the caught one: the same path with another method, or a nearby path.
3. Update `providers/<provider>/README.md`. Add a row to the policy overview, and a section under "Policies in detail" with the calls, the reason, the basis and the source:
   - **Provider requirement**: the provider's terms or docs require it. Quote the page.
   - **Provider recommendation**: the provider recommends the practice. Quote the page.
   - **Project recommendation**: our conservative default. Link the provider docs it rests on, if any. If none says it, write that it follows from what the call does. Never present a project recommendation as the provider's rule.
4. If the count changes, update the providers table and the badges in the root README.
5. Run the tests, then open a pull request.

A new provider needs its OpenAPI 3 spec pinned in [tests/specs.yaml](tests/specs.yaml), by commit URL and sha256. A provider that publishes one spec per API pins each one it uses under `specs`. A spec published only at an address whose content changes is pinned to a Wayback Machine copy. A maintainer adds it in a separate pull request, because the tests read that file from `main`.

## Tests

```sh
pip install -r tests/requirements.txt
pytest tests
```

| File | What it checks |
|---|---|
| `tests/test_policies.py` | Each file follows the schema. Every example gives the result it expects. Every policy has a caught and an allowed example. A trailing slash, a query string or upper-case text doesn't get around a policy. |
| `tests/test_spec.py` | Every method, path and body field a policy names exists in the provider's pinned spec, with a type its values fit. A misspelt path would otherwise match nothing. |
| `tests/test_docs.py` | Each provider README lists exactly the policies in its file, with the same action and a basis. The root README's counts, statuses and examples match the files. Links work. |

`tests/engine.py` is a small reference evaluator for the format, used by the tests. Specs are downloaded once into `.spec-cache/`, with a few retries if the host refuses or is busy, and refused if their sha256 doesn't match. CI keeps the cache between runs, keyed on `tests/specs.yaml`.

## Weakening a policy

A change that makes a policy weaker fails CI unless a maintainer adds the `weakening` label to the pull request. Weaker means removed, a milder action, fewer calls covered, a new or narrower condition, or a looser limit. To check before you push:

```sh
python check_weakening.py origin/main
```

## CI

[.github/workflows/check.yml](.github/workflows/check.yml) runs on every pull request and push to `main`:

- **tests**: `pytest tests`, with `tests/` and `schema/` taken from `main`, so a pull request can't change the checks it is held to.
- **weakening**: `check_weakening.py` against `main` (pull requests only).
- **swytchcode-lint**: also runs `swytchcode policy lint` on each file, once `CLI_VERSION` in the workflow names a swytchcode npm release that has it. Until then the job says so and passes.

## Releases

Maintainers publish a signed release by pushing a tag. See [.github/RELEASING.md](.github/RELEASING.md).
