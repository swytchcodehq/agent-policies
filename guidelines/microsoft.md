# Microsoft Graph (Microsoft 365)

The policies in [providers/microsoft.yaml](../providers/microsoft.yaml) cover Microsoft Graph v1.0. They block permanent deletes and new app credentials, and hold sending mail and chat messages, inbox rules, sharing, user and group changes, role and permission grants, and Conditional Access for a person's approval. This page covers what Microsoft recommends that a per-call policy can't enforce.

## Permissions

- **Request the least privileged permissions that work.** Microsoft recommends delegated permissions, which act as a signed-in person, whenever they meet the app's needs. Application permissions act without anyone signed in, often across the whole tenant. *(Microsoft recommendation)*
- **Avoid tenant-wide application permissions such as `Mail.Send`, `Files.ReadWrite.All` and `Directory.ReadWrite.All` for an agent.** Where you need them, limit which mailboxes and sites the app can reach with the controls Exchange Online and SharePoint offer.
- **Admin consent is a decision for an administrator.** An agent should never be the one granting it. The `role-and-permission-grants-need-approval` policy holds the calls that grant it.

## Paths with `/me` and `/users/{id}`

The same action has a `/me/...` path and a `/users/{user-id}/...` path, and the policies list both. Graph also lets you reach a mailbox through other paths, such as a message inside a named mail folder. Those paths aren't covered, so keep permissions narrow as well.

## Throttling

Graph returns `429` with a `Retry-After` header when you're throttled. Wait that long before retrying. Don't retry `sendMail` blindly after a timeout: the first attempt may have been sent.

## What these policies don't cover

- The beta endpoint (`https://graph.microsoft.com/beta`), which has another spec.
- Batch requests (`POST /$batch`), which carry many calls in one. Hold or refuse `$batch` in your project if the agent doesn't need it.
- Creating drafts, events and files, which stay inside the account until sent or shared.

## Sources

- [Overview of Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-overview)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Best practices for using Microsoft Graph](https://learn.microsoft.com/en-us/graph/best-practices-concept)
- [Microsoft Graph throttling guidance](https://learn.microsoft.com/en-us/graph/throttling)
- [Least privileged access](https://learn.microsoft.com/en-us/entra/identity-platform/secure-least-privileged-access)

Reviewed 2026-12-09.
