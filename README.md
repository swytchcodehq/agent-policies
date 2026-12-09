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

<h3 align="center">Policies available</h3>
<p align="center">
  <a href="providers/stripe/" title="Stripe: 16 policies"><img src="assets/logos/stripe.svg" alt="Stripe" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/github/" title="GitHub: 17 policies"><img src="assets/logos/github.svg" alt="GitHub" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/microsoft/" title="Microsoft Graph: 15 policies"><img src="assets/logos/microsoft.svg" alt="Microsoft Graph" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/notion/" title="Notion: 6 policies"><img src="assets/logos/notion.svg" alt="Notion" height="48"></a>
</p>

<h3 align="center">Guidance now, policies planned</h3>
<p align="center">
  <a href="providers/google-workspace/" title="Google Workspace: guidance only"><img src="assets/logos/google-workspace.svg" alt="Google Workspace" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/slack/" title="Slack: guidance only"><img src="assets/logos/slack.svg" alt="Slack" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/hubspot/" title="HubSpot: guidance only"><img src="assets/logos/hubspot.svg" alt="HubSpot" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/salesforce/" title="Salesforce: guidance only"><img src="assets/logos/salesforce.svg" alt="Salesforce" height="48"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="providers/aws/" title="AWS: guidance only"><img src="assets/logos/aws.svg" alt="AWS" height="48"></a>
</p>

Click a logo for the provider's page: its policies, why each exists, and the provider docs they rest on. Providers with policies also have a machine-readable `policies.yaml`.

## Using the policies

### With any agent

Works with Claude Code, Codex, Hermes, OpenClaw, LangGraph and any other agent that can read a skill. The skill, [SKILL.md](SKILL.md), has the agent check each API call against the policies before making it.

Install it with one command:

```sh
# Claude Code
curl -fsSL --create-dirs -o ~/.claude/skills/api-agent-policies/SKILL.md https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md

# Codex
curl -fsSL --create-dirs -o ~/.agents/skills/api-agent-policies/SKILL.md https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md

# OpenClaw
curl -fsSL --create-dirs -o ~/.openclaw/workspace/skills/api-agent-policies/SKILL.md https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md

# Hermes
hermes skills install https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md
```

Or ask your agent: *"Install the agent skill at https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md"*. For LangGraph and other frameworks without skills, pass the file's text as the agent's system prompt.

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
