# Sources and guidelines

Every provider has three files:

| File | What it holds | Checked by |
|---|---|---|
| `providers/<provider>.yaml` | The policies: calls an agent should not make on its own. See [FORMAT.md](FORMAT.md). | `swytchcode policy lint`, against the spec in `specs.yaml` |
| `sources/<provider>.yaml` | Where each policy comes from. | `sources.schema.json` and `scripts/check_sources.py` |
| `guidelines/<provider>.md` | The provider's guidance that a policy can't enforce: keys, scopes, retries, settings to change. | `scripts/check_sources.py` |

A provider whose API can't be described in policies yet has only a guidelines page, which says why.

## Who says so

Each policy is marked with one of three authorities:

| Authority | Use it when |
|---|---|
| `provider_requirement` | The provider's terms or docs require it, in words a reader can find. |
| `provider_recommendation` | The provider's docs recommend it. |
| `swytchcode_default` | It's our judgement. Most policies are: providers rarely say "ask a person first". |

Never mark a policy as the provider's when it is ours. The evidence for a `swytchcode_default` policy is the provider's description of what the call does: that a deletion can't be undone, that a link lets anyone in. It backs the policy's `why`, not the decision to hold the call.

## A sources file

```yaml
provider: stripe
reviewed_at: 2026-12-09
policies:
  no-customer-deletion:
    authority: swytchcode_default
    confidence: high
    evidence:
      - title: Delete a customer
        url: https://docs.stripe.com/api/customers/delete
        section: Delete a customer
        says: Permanently deletes a customer. It cannot be undone.
  large-payments-need-approval:
    authority: swytchcode_default
    confidence: medium
    note: The 1,000 threshold is a starting point.
```

| Key | Required | Meaning |
|---|---|---|
| `provider` | yes | The same name as in the provider file. |
| `reviewed_at` | yes | When the evidence was last checked against the provider's docs, as `YYYY-MM-DD`. |
| `policies` | yes | One record for each policy id in the provider file, and no others. |
| `authority` | yes | `provider_requirement`, `provider_recommendation` or `swytchcode_default`. |
| `confidence` | yes | `high`, `medium` or `low`: how sure we are that the policy's `why` is right. |
| `evidence` | for provider authorities | Pages that back the policy: `title`, `url` (https), `section`, and `says`, what the page says in a sentence or two. Quote or paraphrase closely; don't add to it. |
| `note` | no | Anything a reviewer should know, such as why there is no evidence. |

A `swytchcode_default` policy with neither evidence nor a note gets a warning.

## A guidelines page

Start with `# <Provider>`, then cover:

- what the policies cover, in a sentence;
- what to set up outside them, such as narrow keys or scopes, marked *(Provider recommendation)* or *(Provider requirement)* where the provider says so;
- what the policies can't cover, and why;
- a `## Sources` section listing the pages it is based on.

Links must be https or point at files in this repo.

## Checks

CI runs on every pull request:

1. Each sources file matches `sources.schema.json`.
2. `scripts/check_sources.py` checks that:
   - each provider file has a sources file and a guidelines page;
   - each policy has exactly one record, and no record names a policy that doesn't exist;
   - provider authorities have evidence;
   - `reviewed_at` is a real date and not in the future;
   - guidelines pages have a heading, a Sources section, and working local links.

A sources file not reviewed for a year gets a warning, and the weekly drift job lists it.

Run the same checks locally:

```sh
pip install pyyaml check-jsonschema
check-jsonschema --schemafile sources.schema.json sources/*.yaml
python scripts/check_sources.py
```
