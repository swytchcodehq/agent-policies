# Recommended policies for AI agents

Rules for what an AI agent should not do on its own with a provider's API: which calls to block, which to hold for a person's approval, and which to log.

Each provider has one file in `providers/`. A policy names the API calls it covers by HTTP method and path, as in the provider's own API reference, so you can read and apply these rules whatever tools you use.

## Providers

| Provider | Policies | Checked against | Guidelines |
|---|---|---|---|
| Stripe | [16](providers/stripe.yaml) | Stripe's OpenAPI spec | [stripe.md](guidelines/stripe.md) |
| GitHub | [17](providers/github.yaml) | GitHub's REST API description | [github.md](guidelines/github.md) |
| Microsoft Graph | [15](providers/microsoft.yaml) | Microsoft Graph v1.0 OpenAPI | [microsoft.md](guidelines/microsoft.md) |
| Notion | [6](providers/notion.yaml) | The OpenAPI spec in Notion's MCP server | [notion.md](guidelines/notion.md) |
| Google Workspace | not yet | no OpenAPI 3 spec | [google-workspace.md](guidelines/google-workspace.md) |
| Slack | not yet | spec is OpenAPI 2 | [slack.md](guidelines/slack.md) |
| HubSpot | not yet | one spec per API | [hubspot.md](guidelines/hubspot.md) |
| Salesforce | not yet | base URL differs per org | [salesforce.md](guidelines/salesforce.md) |
| AWS | not in this format | actions aren't in the path | [aws.md](guidelines/aws.md) |

Each guidelines page covers what the provider recommends that a policy can't enforce, such as narrow keys and scopes, and why a provider has no policy file yet. [sources/](sources) records where each policy comes from: the provider's own words, or our judgement. [SOURCES.md](SOURCES.md) explains both.

## An example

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

The format is described in [FORMAT.md](FORMAT.md) and [schema.json](schema.json).

## Using them

**With Swytchcode**, add a provider's policies to your project:

```sh
swytchcode policy add --recommended <provider>
```

This downloads the newest [release](../../releases), which holds every provider's file and is signed by Swytchcode, from the Swytchcode API or from this repo, and refuses it if the signature doesn't check out. The CLI shows every policy before adding it and only adds new ones, so policies you edited or removed stay as you left them. When a later release changes policies you added, `swytchcode policy add --recommended <provider> --update` shows each change and asks which to take.

To use a file of your own, or one from a fork, use `swytchcode policy add --from <file or https URL>`. That file isn't signed, so the CLI says so, and applies every other check. `swytchcode policy convert <file>` shows what a file becomes without writing anything.

**Elsewhere**, read the files directly. Each policy says which calls it covers (`match`), when it applies (`when`, `limit`) and what to do (`action`). The examples show the result expected for real calls, so they double as test cases.

## What these policies can do

A policy can only make an agent do less. The actions are `deny`, `require_approval` and `log`. The format has no way to allow a call, change it, or turn off another rule, so a file can't open up anything you have restricted.

The policies come after the provider's own limits, not instead of them. Give the agent the narrowest key, token or scopes that work; each guidelines page says how.

## Contributing

1. Edit or add a file in `providers/`. For a new provider, start from drafts made from its spec, then rewrite, tighten and prune them:
   ```sh
   npx swytchcode policy draft --spec <the provider's OpenAPI spec> --provider <provider> --out providers/<provider>.yaml
   ```
2. Take paths and field names from the provider's API spec, and set `spec` to the version you checked.
3. Give each policy at least one example it catches and one it lets through.
4. Add a record for each policy to `sources/<provider>.yaml`, and say what the provider recommends that policies can't enforce in `guidelines/<provider>.md`. See [SOURCES.md](SOURCES.md).
5. Check it locally with the spec URL from `specs.yaml`:
   ```sh
   npx swytchcode policy lint providers/<provider>.yaml --spec <url from specs.yaml>
   python scripts/check_sources.py
   ```
6. Open a pull request. A maintainer adds the provider's spec to `specs.yaml` if it isn't there yet. CI checks the file against the schema, runs every example, checks paths and fields against the provider's spec pinned in `specs.yaml`, and checks the sources and guidelines.

A change that makes a policy weaker needs a maintainer's approval. Weaker means a narrower match, a higher threshold or a milder action.

Merged changes reach Swytchcode users with the next release. [RELEASING.md](RELEASING.md) explains how maintainers publish one.

## Licence

[Apache-2.0](LICENSE).
