# Agent Policies

**Default safety policies for AI agents using APIs.**

[![Tests](https://github.com/swytchcodehq/agent-policies/actions/workflows/check.yml/badge.svg)](https://github.com/swytchcodehq/agent-policies/actions/workflows/check.yml)
![Policies](https://img.shields.io/badge/policies-115-blue)
![Examples](https://img.shields.io/badge/examples-292-blue)
[![License](https://img.shields.io/github/license/swytchcodehq/agent-policies)](LICENSE)

AI agents can read data, move money, change records, delete resources and change permissions through APIs. This repository recommends what agents should not do on their own.

Each provider has a set of policies that say what should happen when an agent makes a particular API call:

- **Deny**: the agent can't make the call.
- **Require approval**: a person must approve the call before it runs.
- **Log**: the call runs and is recorded, so you can see how often it happens.

Calls that no policy covers are allowed.

## Providers

<p align="center"><img src="providers.svg" alt="Stripe, GitHub, Microsoft, Notion, Google, Slack, AWS, Salesforce, HubSpot, Shopify, Jira, Linear, Zendesk, PayPal, Discord and many more" width="100%"></p>

**Policies available:** [Stripe](providers/stripe/) (16), [GitHub](providers/github/) (17), [Microsoft Graph](providers/microsoft/) (15), [Notion](providers/notion/) (6), [HubSpot](providers/hubspot/) (12), [Jira](providers/jira/) (10), [Zendesk](providers/zendesk/) (14), [PayPal](providers/paypal/) (11), [Discord](providers/discord/) (14)

**Guidance now, policies planned:** [Google Workspace](providers/google-workspace/), [Slack](providers/slack/), [Salesforce](providers/salesforce/), [Shopify](providers/shopify/), [Linear](providers/linear/), [AWS](providers/aws/)

Shopify and Linear have GraphQL APIs, where every call goes to one address, so their pages list the mutations to hold for approval until the format can match them. More providers are on the way. Each provider page lists its policies, why each exists, and the provider docs they rest on.

## Using the policies

### With any agent

Works with Claude Code, Codex, Hermes, OpenClaw, LangGraph and any other agent that can read a skill. The skill, [SKILL.md](SKILL.md), has the agent check each API call against the policies before making it.

Install it with one prompt to your agent:

```sh
Install the agent skill at https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md
```
For LangGraph and other frameworks without skills, pass the file's text as the agent's system prompt.

### With Swytchcode

A skill asks the agent to follow the policies, but nothing stops an agent that doesn't. [Swytchcode](https://swytchcode.com) enforces them outside the agent: every API call goes through it, denied calls are refused, and calls that need approval wait for a person, then run.

```sh
npm install -g swytchcode
swytchcode policy add --recommended stripe
```

## How policies work

A policy matches API calls by method and path, can look at the request body and at totals over time, and says what happens. This one holds Stripe payouts once they pass 10,000 in a day:

```yaml
- id: payouts-daily-total
  title: Payouts over 10,000 USD, EUR or GBP in a day need approval
  match:
    - method: POST
      path: /v1/payouts
  when:
    - field: currency
      op: in
      value: [usd, eur, gbp]
  limit:
    sum: amount
    max: 1000000        # in cents
    window: 24h
  action: require_approval
```

Every policy also has examples of calls it catches and calls it lets through, and the tests run them. Some calls and what the policies say:

| Provider | Call | Result |
|---|---|---|
| [Stripe](providers/stripe/) | `POST /v1/refunds` | Require approval |
| [Stripe](providers/stripe/) | `DELETE /v1/customers/cus_123` | Deny |
| [Stripe](providers/stripe/) | `GET /v1/customers/cus_123` | Allow |
| [GitHub](providers/github/) | `DELETE /repos/acme/api` | Deny |
| [GitHub](providers/github/) | `POST /repos/acme/api/actions/workflows/ci.yml/dispatches` | Log |
| [Microsoft Graph](providers/microsoft/) | `POST /me/sendMail` | Require approval |
| [HubSpot](providers/hubspot/) | `POST /crm/v3/objects/contacts/gdpr-delete` | Require approval |
| [Jira](providers/jira/) | `POST /rest/api/3/bulk/issues/delete` | Deny |
| [Zendesk](providers/zendesk/) | `POST /api/v2/api_tokens` | Deny |
| [PayPal](providers/paypal/) | `POST /v1/payments/payouts` | Require approval |
| [Discord](providers/discord/) | `POST /channels/123/invites` | Log |
| [Discord](providers/discord/) | `GET /guilds/123/members` | Allow |

These are recommended defaults, not rules the providers impose. Each provider page labels every policy as a provider requirement, a provider recommendation or a project recommendation, and links the docs it rests on. The format is in [schema/README.md](schema/README.md); review and change the policies before you enforce them.

## Contributing

Contributions for new providers and improvements to existing policies are welcome. Every policy should:

- Name the API calls it covers, as in the provider's API spec.
- Explain why it exists.
- Link to the provider's official docs where they support it.
- Include examples of calls it catches and calls it lets through. These run as tests.

Say clearly whether a policy is a provider requirement, a provider recommendation, or a recommendation of this project. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE)
