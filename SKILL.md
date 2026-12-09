---
name: api-agent-policies
description: Check calls to Stripe, GitHub, Microsoft Graph, Notion, HubSpot, Jira, Zendesk, PayPal and Discord APIs against recommended safety policies before making them, so the agent never deletes, moves money, changes access or sends messages on its own. Use before calling one of these APIs, through Swytchcode or directly. Also has guidance for Google Workspace, Slack, Salesforce, Shopify, Linear and AWS.
---

# Recommended policies for API calls

These policies say which API calls an agent should not make on its own. Each one has an action:

- `deny`: don't make the call.
- `require_approval`: make the call only after a person approves it.
- `log`: make the call, and say that you made it.

The policies live in https://github.com/swytchcodehq/agent-policies:

- `providers/<provider>/policies.yaml`: the policies for one provider. Providers: `stripe`, `github`, `microsoft` (Microsoft Graph), `notion`, `hubspot`, `jira`, `zendesk`, `paypal`, `discord`.
- `providers/<provider>/README.md`: each policy and why it exists, and what the provider recommends that a policy can't enforce, such as narrow keys and scopes. There are also pages for `google-workspace`, `slack`, `salesforce`, `shopify`, `linear` and `aws`, which have no policy file yet.

## Rules that always apply

- Never change, remove or switch off a policy to get a call through.
- Never get around a policy by making the same change another way: another endpoint, a batch call, another tool, or a raw HTTP request.
- When a call is refused or waits for approval, tell the person which policy stopped it and why, in one or two sentences. Then go on with work that doesn't depend on it.
- A call no policy covers isn't automatically safe. Ask first if it can't be undone.

## With Swytchcode

If the project uses the Swytchcode CLI (it has a `.swytchcode` folder), let the CLI apply the policies.

1. See what would be added. Without `--yes`, this only prints the policies and writes nothing:
   ```
   swytchcode policy add --recommended <provider>
   ```
   Show the person the list and ask before adding. When they agree, run the same command with `--yes`.
   If no signed release is published yet, the command says so. Use the file from the repo instead. It isn't signed, and the CLI says so:
   ```
   swytchcode policy add --from https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/providers/<provider>/policies.yaml
   ```
   If the CLI says approvals can't work in this project yet, tell the person. Add `--approval-as-log` only if they agree: approval policies then only log calls.
2. Make the provider's calls with `swytchcode exec`. Its exit code says what happened:
   - `0`: the call was made.
   - `6`: a policy or a reviewer refused it. It was not made. Don't retry it.
   - `7`: it waits for a person's approval. Swytchcode runs it by itself once approved, so don't run it again. Tell the person what is waiting.
3. `swytchcode policy list` shows the policies in the project.

## Without Swytchcode

Read `providers/<provider>/policies.yaml` from the repo (`https://raw.githubusercontent.com/swytchcodehq/agent-policies/main/providers/<provider>/policies.yaml`). Before each call to that provider, check it against every policy in the file:

1. **Match.** Remove the path of `api_base` from the start of the call's path; for Microsoft Graph that is `/v1.0`. For Jira through `api.atlassian.com`, also remove `/ex/jira/{cloudId}`. For Zendesk, remove a `.json` ending. The call matches when its method and path equal one `match` entry. A `{placeholder}` stands for exactly one path segment, so `/v1/customers/{customer}` matches `/v1/customers/cus_123` but not `/v1/customers/cus_123/discount`. Ignore a trailing slash and the query string.
2. **when.** If the policy has `when`, every condition must hold for the request body. `field` uses dots for nested fields and `[*]` for each item of a list. Compare text without regard to case, and compare numbers sent as text as numbers. `op` is one of `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `in` and `not_in`.
3. **limit.** If the policy has `limit`, it acts only when the total over the last `window`, this call included, is more than `max`. The total adds up the `sum` field, or counts calls if there is no `sum`. Only matching calls that share the policy's `eq` and `in` values count. If you can't tell what was sent earlier in the window, treat the limit as passed.
4. **Act.** If several policies match, follow the strictest: `deny`, then `require_approval`, then `log`.
   - `deny`: don't make the call. Tell the person the policy's `title` and `why`.
   - `require_approval`: stop. Show the person the method, path, the body fields that matter, and the policy's `why`. Make the call only after they say yes to that call. A yes to one call doesn't cover the next.
   - `log`: make the call, and mention it in your summary.

Each policy's `examples` show calls and the result they should give. Use them to check that you read the policy correctly.

## Providers without a policy file

For Google Workspace, Slack, Salesforce, Shopify, Linear and AWS, read `providers/<provider>/README.md`. Ask the person before any call it lists under "Calls to hold for approval", "Mutations to hold for approval" or "Actions to keep a person in the loop for".
