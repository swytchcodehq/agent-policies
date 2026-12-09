# Slack

**Status: planned. Guidance only, no machine-readable policies yet.** Slack's published Web API spec is OpenAPI 2 (Swagger), and policy files are checked against OpenAPI 3. A Slack file will follow once there is an OpenAPI 3 spec CI can check it against. The Web API is simple to match when it does: every method is its own path, such as `POST /api/chat.postMessage`.

## Tokens and scopes

- **Use a bot token with the fewest scopes the agent needs.** A user token acts as the person who installed the app and sees everything they can. *(Slack recommendation)*
- **Don't give an agent `admin.*` scopes.** They change the whole workspace or organization.
- **Ask for `channels:history` or `groups:history` only if the agent must read conversations**, and only for the channels it is added to.

## Calls to hold for approval

Candidates for the Slack file, to hold in your own project until then:

- Posting in someone's name or to many people: `chat.postMessage`, `chat.scheduleMessage`, `chat.postEphemeral`, and file uploads to channels.
- Deleting: `chat.delete`, `files.delete`.
- Membership and invitations: `conversations.invite`, `conversations.kick`, `conversations.inviteShared`, `admin.users.invite`.
- Workspace changes: any `admin.*` method.

## Rate limits and retries

Slack rate-limits each method by tier and answers `429` with a `Retry-After` header. Don't retry `chat.postMessage` blindly after a timeout, or the message can be posted twice.

## Terms

Slack's API terms and developer policy cover data use, retention and bulk messaging. They bind the app's developer; a per-call policy can't enforce them.

## Official sources

- [Web API methods](https://api.slack.com/methods)
- [Scopes](https://api.slack.com/scopes)
- [Token types](https://api.slack.com/authentication/token-types)
- [Rate limits](https://api.slack.com/apis/rate-limits)
- [Slack API terms of service](https://slack.com/terms-of-service/api)
- [Slack developer policy](https://docs.slack.dev/developer-policy/)

Reviewed 2026-12-09.
