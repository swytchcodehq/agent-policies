# Linear

**Status: guidance only, no machine-readable policies yet.** Linear's API is GraphQL only: every call is `POST https://api.linear.app/graphql`, and what it does is in the query text, such as `mutation { issueDelete(...) }`. A policy file matches only the method, path and body fields, so it can't tell a delete from a read. A Linear file needs a format that can match GraphQL operations.

## Access

- **Limit the API key.** A Linear API key can be restricted to Read, Write, Admin, Create and update issues, or Create comments, and to specific teams. Give an agent the narrowest that works, and never Admin. *(Provider documentation, [API and webhooks](https://linear.app/docs/api-and-webhooks))*
- **With OAuth, ask for the narrowest scopes**, such as `read` with `issues:create` or `comments:create` rather than `write`. Don't ask for `admin`. *(Project recommendation, [OAuth 2.0](https://linear.app/developers/oauth-2-0-authentication))*
- **Use `actor=app`** if the agent's work should show as the app's rather than a person's. Linear: "The actor is not a permission; request permissions using scope."
- Workspace admins can stop members from creating API keys. *([Security and access](https://linear.app/docs/security-and-access))*

## Mutations to hold for approval

Until there is a file, hold these in your own project:

| Risk | Mutations |
|---|---|
| Deleting | `issueDelete` (to the trash, or for good with `permanentlyDelete`), `projectDelete`, `teamDelete` (permanent after 30 days) |
| Many issues at once | `issueBatchUpdate` (up to 50 issues) |
| Data leaves Linear | `webhookCreate`, which sends workspace events to the URL it names |

`issueArchive` and comments are an agent's everyday work, and candidates for logging rather than approval.

## Rate limits

Linear limits both requests (2,500 an hour for an API key, 5,000 for an OAuth app) and query complexity. Read the `X-RateLimit-Requests-Remaining` and `X-RateLimit-Complexity-Remaining` headers, and wait for `Retry-After` on a `429`. Prefer webhooks to polling. *(Provider documentation, [rate limiting](https://linear.app/developers/rate-limiting))*

## Webhooks

Check the `Linear-Signature` header, an HMAC-SHA256 of the raw body, and reject deliveries whose `webhookTimestamp` is more than a minute old. *(Provider recommendation, [webhooks](https://linear.app/developers/webhooks))*

## Official sources

- [API and webhooks](https://linear.app/docs/api-and-webhooks)
- [Developer docs](https://linear.app/developers)
- [GraphQL API](https://linear.app/developers/graphql)
- [OAuth 2.0 authentication](https://linear.app/developers/oauth-2-0-authentication)
- [Rate limiting](https://linear.app/developers/rate-limiting)
- [Webhooks](https://linear.app/developers/webhooks)
- [Security and access](https://linear.app/docs/security-and-access)
- [Linear GraphQL schema](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql)

Reviewed 2026-12-10.
