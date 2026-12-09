# Zendesk

Recommended safety policies for AI agents using the Zendesk Support API: tickets, users, organizations, business rules, credentials and exports. They are conservative starting points: review them and change what doesn't fit your account.

**Machine-readable rules:** [policies.yaml](policies.yaml), 14 policies, checked against Zendesk's official Support API OpenAPI spec (`oas.yaml`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Public replies to customers need approval](#public-replies-need-approval) | Require approval | A public comment is sent to the requester and everyone copied on the ticket, in the company's name. | Project recommendation |
| [Updating or marking many tickets as spam at once needs approval](#bulk-ticket-updates-need-approval) | Require approval | One call changes up to 100 tickets, and can send a reply to every requester on them. | Project recommendation |
| [Marking a ticket as spam needs approval](#marking-spam-needs-approval) | Require approval | The same call suspends the requester, not just the ticket. | Project recommendation |
| [Deleting tickets needs approval](#deleting-tickets-needs-approval) | Require approval | Deleted tickets disappear from views and the customer's history until someone restores them, and a deleted ticket can then be deleted for good. | Project recommendation |
| [Permanently deleting tickets needs approval](#permanent-ticket-deletes-need-approval) | Require approval | Zendesk says this can't be undone. | Project recommendation |
| [Deleting users needs approval](#deleting-users-needs-approval) | Require approval | Zendesk deletes the user and their associated records, and says deleted users can't be recovered. | Project recommendation |
| [Permanently deleting a user needs approval](#permanent-user-deletes-need-approval) | Require approval | All of the user's information is deleted and can't be recovered. It is also how data deletion requests are carried out, so a person should confirm it is that. | Project recommendation |
| [Suspending a user needs approval](#suspending-users-needs-approval) | Require approval | A suspension blocks the user, on every channel or on the ones it names, until someone lifts it. | Project recommendation |
| [Making someone an agent or admin needs approval](#staff-roles-need-approval) | Require approval | Agents work on customers' tickets and see their personal data. Admins have every agent ability plus control of the account. | Project recommendation |
| [Merging tickets, users or organizations needs approval](#merges-need-approval) | Require approval | The API has no call to undo a merge. Merging organizations deletes the losing one, and Zendesk says it is irreversible. | Project recommendation |
| [Redacting comment text needs approval](#redaction-needs-approval) | Require approval | Zendesk says redaction is permanent, and nobody can see afterwards what was removed. | Project recommendation |
| [Changing triggers and automations needs approval](#business-rule-changes-need-approval) | Require approval | Triggers and automations act on every ticket that meets their conditions, including emailing customers and changing assignees. | Project recommendation |
| [Creating API tokens or OAuth client secrets is denied](#credential-creation-is-denied) | Deny | The response holds a credential that can act for the account. Zendesk warns that API tokens can impersonate anyone in it, admins included. | Project recommendation |
| [Incremental exports are logged](#incremental-exports-are-logged) | Log | An export pages through every ticket or user in the account, up to 1,000 per page, with their personal data. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Paths ending in `.json`

Zendesk also accepts each path with `.json` on the end, such as `/api/v2/tickets/update_many.json`. Strip it before matching. Otherwise `PUT /api/v2/tickets/update_many.json` looks like an update to one ticket whose ID is `update_many.json`, and gets past the bulk policy.

### Credentials

- **Use OAuth, not API tokens.** Zendesk recommends OAuth because tokens inherit the authorizing user's permissions, support scopes and expire. API tokens are deprecated: "As passwords, API tokens can be used to impersonate anyone in the account, including admins." *(Provider recommendation, [OAuth](https://developer.zendesk.com/documentation/authentication/api-tokens-to-oauth/); [security](https://developer.zendesk.com/api-reference/introduction/security-and-auth/))*
- **Authorize the agent as a user with only the permissions it needs.** With client credentials, "the access token inherits the permissions of the user associated with the OAuth client". *(Provider recommendation)*
- **Delete unused API tokens.** *(Provider recommendation)*

### Rate limits

Zendesk answers `429` with a `Retry-After` header: "Ensure your code handles 429 errors and waits the `Retry-After` interval before retrying requests." Some endpoints have their own lower limits, such as 30 updates to one ticket per 10 minutes, and up to 30 background jobs can run at once. *(Provider recommendation, [rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/))*

### Webhooks

Check `X-Zendesk-Webhook-Signature`: it is `base64(HMACSHA256(TIMESTAMP + BODY))` with the webhook's signing secret and `X-Zendesk-Webhook-Signature-Timestamp`. Treat the secret like any other credential. *(Provider recommendation, [verifying webhooks](https://developer.zendesk.com/documentation/webhooks/verifying/))*

## What these policies don't cover

- Internal notes and single ticket updates such as status, priority and assignee. They are an agent's everyday work.
- Macros, views and groups.
- Webhooks, which are in a separate Zendesk API.

## Policies in detail

### `public-replies-need-approval`

**Require approval.** Public replies to customers need approval.

- **Calls:** `PUT /api/v2/tickets/{ticket_id}`
- **When:** `ticket.comment.public` is true
- **Why:** A public comment is sent to the requester and everyone copied on the ticket, in the company's name.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Ticket comments](https://developer.zendesk.com/api-reference/ticketing/tickets/ticket_comments/): `public` is true for a public comment and false for an internal note. The value set when the ticket was created carries over to later comments unless it is changed.
- **Note:** A comment that leaves out `public` isn't caught, and may still be public. Have the agent always send `public`.

### `bulk-ticket-updates-need-approval`

**Require approval.** Updating or marking many tickets as spam at once needs approval.

- **Calls:** `PUT /api/v2/tickets/update_many`, `PUT /api/v2/tickets/mark_many_as_spam`
- **Why:** One call changes up to 100 tickets, and can send a reply to every requester on them.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Update Many Tickets](https://developer.zendesk.com/api-reference/ticketing/tickets/tickets/): Accepts an array of up to 100 ticket objects, or a comma-separated list of up to 100 ticket ids.

### `marking-spam-needs-approval`

**Require approval.** Marking a ticket as spam needs approval.

- **Calls:** `PUT /api/v2/tickets/{ticket_id}/mark_as_spam`
- **Why:** The same call suspends the requester, not just the ticket.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Mark Ticket as Spam and Suspend Requester](https://developer.zendesk.com/api-reference/ticketing/tickets/tickets/): The call's own name says what it does to the requester.

### `deleting-tickets-needs-approval`

**Require approval.** Deleting tickets needs approval.

- **Calls:** `DELETE /api/v2/tickets/{ticket_id}`, `DELETE /api/v2/tickets/destroy_many`
- **Why:** Deleted tickets disappear from views and the customer's history until someone restores them, and a deleted ticket can then be deleted for good.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Tickets](https://developer.zendesk.com/api-reference/ticketing/tickets/tickets/): Deleted tickets can be restored, or deleted permanently, through the deleted tickets endpoints.

### `permanent-ticket-deletes-need-approval`

**Require approval.** Permanently deleting tickets needs approval.

- **Calls:** `DELETE /api/v2/deleted_tickets/{ticket_id}`, `DELETE /api/v2/deleted_tickets/destroy_many`
- **Why:** Zendesk says this can't be undone.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Delete Ticket Permanently](https://developer.zendesk.com/api-reference/ticketing/tickets/tickets/): Permanently deletes a soft-deleted ticket. This operation can't be undone.

### `deleting-users-needs-approval`

**Require approval.** Deleting users needs approval.

- **Calls:** `DELETE /api/v2/users/{user_id}`, `DELETE /api/v2/users/destroy_many`
- **Why:** Zendesk deletes the user and their associated records, and says deleted users can't be recovered.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Delete User](https://developer.zendesk.com/api-reference/ticketing/users/users/): Deletes the user and associated records from the account. Deleted users are not recoverable.

### `permanent-user-deletes-need-approval`

**Require approval.** Permanently deleting a user needs approval.

- **Calls:** `DELETE /api/v2/deleted_users/{deleted_user_id}`
- **Why:** All of the user's information is deleted and can't be recovered. It is also how data deletion requests are carried out, so a person should confirm it is that.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Permanently Delete User](https://developer.zendesk.com/api-reference/ticketing/users/users/): Permanently deleting a user deletes all of their information. This information is not recoverable.

### `suspending-users-needs-approval`

**Require approval.** Suspending a user needs approval.

- **Calls:** `POST /api/v2/users/{user_id}/suspension`, `PUT /api/v2/users/{user_id}/suspension`
- **Why:** A suspension blocks the user, on every channel or on the ones it names, until someone lifts it.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [User suspension](https://developer.zendesk.com/api-reference/ticketing/users/users/): Creates a suspension record for a user, on every channel or on the channels in `suspended_channels`.

### `staff-roles-need-approval`

**Require approval.** Making someone an agent or admin needs approval.

- **Calls:** `POST /api/v2/users`, `PUT /api/v2/users/{user_id}`
- **When:** `user.role` is one of agent, admin
- **Why:** Agents work on customers' tickets and see their personal data. Admins have every agent ability plus control of the account.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Users](https://developer.zendesk.com/api-reference/ticketing/users/users/): Zendesk has three user roles: end users, agents and administrators. Administrators have all the abilities of agents, plus administrative abilities.
- **Note:** Agents on the Enterprise plan can also get a custom role through `custom_role_id`, which this policy doesn't check.

### `merges-need-approval`

**Require approval.** Merging tickets, users or organizations needs approval.

- **Calls:** `POST /api/v2/tickets/{ticket_id}/merge`, `PUT /api/v2/users/{user_id}/merge`, `POST /api/v2/organizations/{organization_id}/merge`
- **Why:** The API has no call to undo a merge. Merging organizations deletes the losing one, and Zendesk says it is irreversible.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Merge Organization With Another Organization](https://developer.zendesk.com/api-reference/ticketing/organizations/organizations/): The losing organization will be deleted. This operation is irreversible.

### `redaction-needs-approval`

**Require approval.** Redacting comment text needs approval.

- **Calls:** `PUT /api/v2/tickets/{ticket_id}/comments/{ticket_comment_id}/redact`
- **Why:** Zendesk says redaction is permanent, and nobody can see afterwards what was removed.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Redact String in Comment](https://developer.zendesk.com/api-reference/ticketing/tickets/ticket_comments/): Redaction is permanent. You can't undo the redaction or see what was removed.

### `business-rule-changes-need-approval`

**Require approval.** Changing triggers and automations needs approval.

- **Calls:** `POST /api/v2/triggers`, `PUT /api/v2/triggers/{trigger_id}`, `DELETE /api/v2/triggers/{trigger_id}`, `PUT /api/v2/triggers/update_many`, `DELETE /api/v2/triggers/destroy_many`, `POST /api/v2/automations`, `PUT /api/v2/automations/{automation_id}`, `DELETE /api/v2/automations/{automation_id}`, `PUT /api/v2/automations/update_many`, `DELETE /api/v2/automations/destroy_many`
- **Why:** Triggers and automations act on every ticket that meets their conditions, including emailing customers and changing assignees.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `credential-creation-is-denied`

**Deny.** Creating API tokens or OAuth client secrets is denied.

- **Calls:** `POST /api/v2/api_tokens`, `PUT /api/v2/oauth/clients/{oauth_client_id}/generate_secret`
- **Why:** The response holds a credential that can act for the account. Zendesk warns that API tokens can impersonate anyone in it, admins included.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Security and authentication](https://developer.zendesk.com/api-reference/introduction/security-and-auth/): "As passwords, API tokens can be used to impersonate anyone in the account, including admins."

### `incremental-exports-are-logged`

**Log.** Incremental exports are logged.

- **Calls:** `GET /api/v2/incremental/tickets`, `GET /api/v2/incremental/tickets/cursor`, `GET /api/v2/incremental/ticket_events`, `GET /api/v2/incremental/users`, `GET /api/v2/incremental/users/cursor`, `GET /api/v2/incremental/organizations`
- **Why:** An export pages through every ticket or user in the account, up to 1,000 per page, with their personal data.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Incremental exports](https://developer.zendesk.com/api-reference/ticketing/ticket-management/incremental_exports/): Returns items that changed or were created since the last request, up to 1,000 per page.

## Official sources

- [Security and authentication](https://developer.zendesk.com/api-reference/introduction/security-and-auth/)
- [Using OAuth instead of API tokens](https://developer.zendesk.com/documentation/authentication/api-tokens-to-oauth/)
- [Rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/)
- [Tickets](https://developer.zendesk.com/api-reference/ticketing/tickets/tickets/)
- [Users](https://developer.zendesk.com/api-reference/ticketing/users/users/)
- [Incremental exports](https://developer.zendesk.com/api-reference/ticketing/ticket-management/incremental_exports/)
- [Verifying webhook authenticity](https://developer.zendesk.com/documentation/webhooks/verifying/)
- [Developer terms](https://www.zendesk.com/company/agreements-and-terms/developer-terms-of-use/)

Reviewed 2026-12-10.
