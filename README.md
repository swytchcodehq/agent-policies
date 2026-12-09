# Agent Policies

**Default safety policies for AI agents using APIs.**

[![Tests](https://github.com/swytchcodehq/agent-policies/actions/workflows/check.yml/badge.svg)](https://github.com/swytchcodehq/agent-policies/actions/workflows/check.yml)
![Policies](https://img.shields.io/badge/policies-54-blue)
![Examples](https://img.shields.io/badge/examples-139-blue)
[![License](https://img.shields.io/github/license/swytchcodehq/agent-policies)](LICENSE)

AI agents can read data, move money, change records, delete resources and change permissions through APIs. This repository recommends what agents should not do on their own.

Each provider has a set of policies that say what should happen when an agent makes a particular API call:

- **Deny**: the agent can't make the call.
- **Require approval**: a person must approve the call before it runs.
- **Log**: the call runs and is recorded, so you can see how often it happens.

Calls that no policy covers are allowed.

## Providers

| Provider | Coverage | Policies | Status |
|---|---|---|---|
| [Stripe](providers/stripe/) | Refunds, large payments, payouts, transfers, disputes, billing, webhooks, secrets | 16 | Available |
| [GitHub](providers/github/) | Repositories, organizations, branch protection, access, secrets, releases, deployments | 17 | Available |
| [Microsoft Graph](providers/microsoft/) | Email, files, users, roles, apps, groups, Teams messages, meetings | 15 | Available |
| [Notion](providers/notion/) | Trashing and moving pages, deleting blocks, database properties, comments | 6 | Available |
| [Google Workspace](providers/google-workspace/) | Gmail, Drive, Calendar, admin | | Planned, guidance only |
| [Slack](providers/slack/) | Messages, channels, workspace administration | | Planned, guidance only |
| [HubSpot](providers/hubspot/) | Contacts, deals, CRM records | | Planned, guidance only |
| [Salesforce](providers/salesforce/) | Customer records, CRM operations | | Planned, guidance only |
| [AWS](providers/aws/) | Infrastructure, IAM | | Guidance only |

Each provider folder has a `README.md` with the policies, why each exists and its sources. Available providers also have a `policies.yaml`: the same policies, machine-readable.

## How policies work

Each policy matches API calls by HTTP method and path, as in the provider's API reference, and says what should happen when an agent makes one.

| Provider | Call | Recommendation |
|---|---|---|
| [Stripe](providers/stripe/) | Create a refund: `POST /v1/refunds` | Require approval |
| [Stripe](providers/stripe/) | Delete a customer: `DELETE /v1/customers/cus_123` | Deny |
| [Stripe](providers/stripe/) | Read a customer: `GET /v1/customers/cus_123` | Allow |
| [GitHub](providers/github/) | Delete a repository: `DELETE /repos/acme/api` | Deny |
| [GitHub](providers/github/) | Start a workflow: `POST /repos/acme/api/actions/workflows/ci.yml/dispatches` | Log |
| [Microsoft Graph](providers/microsoft/) | Send an email: `POST /me/sendMail` | Require approval |

A policy can also look at the request body and at totals over time. For example, Stripe payouts need approval once they pass 10,000 USD, EUR or GBP in a day.

These are recommended defaults, not requirements the providers impose. Each provider page labels every policy as a provider requirement, a provider recommendation or a project recommendation, and links the provider's docs it rests on.

## Using the policies

The policies are plain YAML, described in [schema/README.md](schema/README.md), so any API runtime or agent framework can read them. Review and change them before you enforce them.

[Swytchcode](https://swytchcode.com) is one runtime that enforces them. It checks each API call an agent makes against the project's policies and holds calls that need approval until a person approves them:

```sh
swytchcode policy add --recommended stripe
```

To have an agent follow the policies itself, give it the skill in [skills/api-agent-policies](skills/api-agent-policies/SKILL.md).

## Contributing

Contributions for new providers and improvements to existing policies are welcome. Every policy should:

- Name the API calls it covers, as in the provider's API spec.
- Explain why it exists.
- Link to the provider's official docs where they support it.
- Include examples of calls it catches and calls it lets through. These run as tests.

Say clearly whether a policy is a provider requirement, a provider recommendation, or a recommendation of this project. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE)
