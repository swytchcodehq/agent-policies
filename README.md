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

### Give your agent the skill

[SKILL.md](SKILL.md) teaches an agent to check its own API calls against the policies before making them: it doesn't make denied calls, and it asks you before calls that need approval.

The quickest way is to ask your agent:

```text
Install the agent skill at https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md
and follow it whenever you call an API.
```

Or add it yourself:

<details>
<summary><b>Claude Code</b></summary>

```sh
mkdir -p ~/.claude/skills/api-agent-policies
curl -fsSL https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md \
  -o ~/.claude/skills/api-agent-policies/SKILL.md
```

For one project only, use `.claude/skills/` in the project instead.
</details>

<details>
<summary><b>Codex</b></summary>

```sh
mkdir -p ~/.agents/skills/api-agent-policies
curl -fsSL https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md \
  -o ~/.agents/skills/api-agent-policies/SKILL.md
```

For one repository only, use `.agents/skills/` in the repository instead.
</details>

<details>
<summary><b>Hermes</b></summary>

```sh
hermes skills install https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md
```
</details>

<details>
<summary><b>OpenClaw</b></summary>

```sh
mkdir -p ~/.openclaw/workspace/skills/api-agent-policies
curl -fsSL https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md \
  -o ~/.openclaw/workspace/skills/api-agent-policies/SKILL.md
```

`openclaw skills list` should then show `api-agent-policies`.
</details>

<details>
<summary><b>LangGraph and other frameworks</b></summary>

Frameworks without skills can take the skill as the agent's instructions:

```python
import urllib.request
from langchain.agents import create_agent

policies = urllib.request.urlopen("https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/SKILL.md").read().decode()

agent = create_agent(model, tools=tools, system_prompt=policies)
```

To enforce them in code instead, load `providers/<provider>/policies.yaml` and check each tool call before it runs. [tests/engine.py](tests/engine.py) is a small reference evaluator.
</details>

### Enforce them with Swytchcode

A skill asks the agent to follow the policies; nothing stops an agent that doesn't. [Swytchcode](https://swytchcode.com) enforces them outside the agent: every API call goes through it and is checked against the project's policies. Denied calls are refused, and calls that need approval wait until a person approves them, then run.

```sh
swytchcode policy add --recommended stripe
```

The skill works with Swytchcode too: when a project uses Swytchcode, it tells the agent to make calls through `swytchcode exec` and leave the checks to it.

## Contributing

Contributions for new providers and improvements to existing policies are welcome. Every policy should:

- Name the API calls it covers, as in the provider's API spec.
- Explain why it exists.
- Link to the provider's official docs where they support it.
- Include examples of calls it catches and calls it lets through. These run as tests.

Say clearly whether a policy is a provider requirement, a provider recommendation, or a recommendation of this project. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE)
