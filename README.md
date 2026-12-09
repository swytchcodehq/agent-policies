# Agent policies for API providers

[![Check policies](https://github.com/swytchcodehq/agent-policies/actions/workflows/check.yml/badge.svg)](https://github.com/swytchcodehq/agent-policies/actions/workflows/check.yml)
[![Release](https://img.shields.io/github/v/release/swytchcodehq/agent-policies?label=release)](https://github.com/swytchcodehq/agent-policies/releases)
![Policies](https://img.shields.io/badge/policies-54-blue)
![Tests](https://img.shields.io/badge/tests-139-blue)
[![License](https://img.shields.io/github/license/swytchcodehq/agent-policies)](LICENSE)

Rules for what an AI agent should not do on its own with a provider's API: which calls to block, which to hold for a person's approval, and which to log. Each rule names the calls it covers by HTTP method and path, as in the provider's API reference, so any tool can read and apply it.

By [Swytchcode](https://swytchcode.com).

## Providers

| Provider | Policies | Tests | Checked against | Guidelines |
|---|---|---|---|---|
| Stripe | [16](policies/stripe.yaml) | 47 | [stripe/openapi](https://github.com/stripe/openapi), `2026-09-30.endive` | [stripe.md](guidelines/stripe.md) |
| GitHub | [17](policies/github.yaml) | 43 | [github/rest-api-description](https://github.com/github/rest-api-description), 1.1.4 | [github.md](guidelines/github.md) |
| Microsoft Graph | [15](policies/microsoft.yaml) | 36 | [microsoftgraph/msgraph-metadata](https://github.com/microsoftgraph/msgraph-metadata), v1.0 | [microsoft.md](guidelines/microsoft.md) |
| Notion | [6](policies/notion.yaml) | 13 | [makenotion/notion-mcp-server](https://github.com/makenotion/notion-mcp-server), 2.0.0 | [notion.md](guidelines/notion.md) |
| Google Workspace | none yet | | No OpenAPI 3 spec | [google-workspace.md](guidelines/google-workspace.md) |
| Slack | none yet | | Its spec is OpenAPI 2 | [slack.md](guidelines/slack.md) |
| HubSpot | none yet | | A separate spec for each API | [hubspot.md](guidelines/hubspot.md) |
| Salesforce | none yet | | The base URL differs for each org | [salesforce.md](guidelines/salesforce.md) |
| AWS | not in this format | | Most actions aren't in the URL path | [aws.md](guidelines/aws.md) |

Each spec is pinned to a commit and a sha256 in [policies/specs.yaml](policies/specs.yaml). A test is one example call in a policy and the result it should give.

## What's in this repo

```
guidelines/<provider>.md      What the provider recommends, the policies and what each is based on
policies/<provider>.yaml      The policies, one file per provider
policies/README.md            The policy format
skills/api-agent-policies/    A skill that teaches an agent to follow these policies
scripts/check_docs.py         Checks that the guidelines and this README match the policy files
.github/workflows/            CI: check every pull request, and publish releases
```

## A policy

```yaml
- id: refunds-need-approval
  title: Refunds need a person's approval
  why: Money goes back to the customer. Most refunds can't be cancelled through the API once they are made.
  risk: high
  match:
    - method: POST
      path: /v1/refunds
  action: require_approval
  examples:
    - call: POST /v1/refunds
      expect: require_approval
    - call: GET /v1/refunds
      expect: allowed
```

The action is `deny`, `require_approval` or `log`. A policy can only make an agent do less: the format has no way to allow a call, change it, or turn off another policy. [policies/README.md](policies/README.md) describes every key.

Most policies are our defaults, not rules the provider sets: providers rarely say "ask a person first". Each guidelines page says, for every policy, whether the provider recommends it and which part of the provider's docs it rests on.

## Use them

**With Swytchcode.** [Swytchcode](https://docs.swytchcode.com/what-is-swytchcode/) runs an agent's API calls through one CLI, `swytchcode exec`, and checks each call against the project's policies before it is made. A call that needs approval waits until a person approves it, then runs. See [policy rules](https://docs.swytchcode.com/policies/policy-rules/) and [human approval](https://docs.swytchcode.com/policies/human-approval/).

```sh
swytchcode policy add --recommended stripe
```

This downloads the newest signed [release](https://github.com/swytchcodehq/agent-policies/releases), shows each policy and adds the new ones. Policies you edited or removed stay as you left them. `--update` shows what a newer release changes and asks which changes to take. To add a file that isn't in a release, such as one from a fork, use `--from <file or https URL>`.

**With an agent.** Install the skill in [skills/api-agent-policies](skills/api-agent-policies/SKILL.md). It tells the agent to add the policies with Swytchcode when the project uses it, and otherwise to check each call against the policy file itself.

**Anywhere else.** Read the YAML files. Each policy says which calls it covers (`match`), when it applies (`when`, `limit`) and what to do (`action`).

Policies come after the provider's own limits, not instead of them. Give the agent the narrowest key, token or scopes that work; each guidelines page says how.

## Tests

CI runs on every pull request and on every push to `main`:

| Check | What it does |
|---|---|
| Schema | Each policy file follows [policies/schema.json](policies/schema.json). |
| Examples | Every example call gives the result it expects. Each policy needs one call it catches and one it lets through. |
| Spec | Every method, path and body field exists in the provider's OpenAPI spec pinned in `specs.yaml`, with a type the values fit. |
| Weakening | A policy made weaker than on `main` (narrower match, higher threshold, milder action, or removed) fails unless a maintainer adds the `weakening` label. |
| Docs | `scripts/check_docs.py`: each guidelines page lists exactly the policies in its file, the counts above are right, and links to files in this repo work. |

CI takes `schema.json`, `specs.yaml` and the scripts from `main`, so a pull request can't change the rules it is checked against.

Run them locally:

```sh
swytchcode policy lint policies/stripe.yaml --spec <url from policies/specs.yaml>
python scripts/check_docs.py
```

## Contributing

1. Edit `policies/<provider>.yaml`. For a new provider, start from drafts made from its spec, then rewrite and prune them:
   ```sh
   swytchcode policy draft --spec <the provider's OpenAPI spec> --provider <provider> --out policies/<provider>.yaml
   ```
2. Copy paths and field names from the provider's spec. Give each policy an example it catches and one it lets through.
3. In `guidelines/<provider>.md`, list each policy with what it rests on, and say what the provider recommends that a policy can't enforce. Update the table above.
4. Run the tests and open a pull request. For a new provider, a maintainer adds its spec to `policies/specs.yaml`.

## Releases

A maintainer pushes a tag such as `v2026.12.1`. The [release workflow](.github/workflows/release.yml) checks every policy file, bundles them into `recommended-policies.json`, signs it once a maintainer approves, and publishes it as a GitHub release and to the Swytchcode API. The CLI refuses a release whose signature doesn't match a key built into it. [.github/RELEASING.md](.github/RELEASING.md) covers the setup.

## Licence

[Apache-2.0](LICENSE).
