# Jira

Recommended safety policies for AI agents using the Jira Cloud platform REST API (v3): issues, bulk operations, projects, permissions, groups and webhooks. They are conservative starting points: review them and change what doesn't fit your site.

**Machine-readable rules:** [policies.yaml](policies.yaml), 10 policies, checked against Atlassian's official Jira Cloud platform OpenAPI spec (`swagger-v3.v3.json`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Deleting an issue needs approval](#deleting-issues-needs-approval) | Require approval | The issue goes for everyone, and with deleteSubtasks so do its subtasks. The API has no call to restore it. | Project recommendation |
| [Bulk issue deletes are denied](#bulk-issue-deletes-are-denied) | Deny | One call deletes up to 1,000 issues. A person should do that in Jira, where they can see what they are deleting. | Project recommendation |
| [Bulk edits, moves and transitions need approval](#bulk-issue-changes-need-approval) | Require approval | One call changes up to 1,000 issues, and moving issues between projects can change who can see them. | Project recommendation |
| [Deleting a project needs approval](#deleting-projects-needs-approval) | Require approval | A project holds all of its issues, boards and settings, and every person working in it loses them. | Project recommendation |
| [Changing permission schemes needs approval](#permission-scheme-changes-need-approval) | Require approval | A permission scheme decides who can browse, edit, delete and administer every project that uses it. | Project recommendation |
| [Changing issue security needs approval](#issue-security-changes-need-approval) | Require approval | Issue security levels hide issues from everyone outside them. Changing a scheme or its members can expose confidential issues or hide them from the people working on them. | Project recommendation |
| [Changing group membership or project roles needs approval](#access-changes-need-approval) | Require approval | Groups and project roles carry permissions, so adding someone gives them access, and removing someone takes it away. | Project recommendation |
| [Removing a user from Jira needs approval](#deleting-users-needs-approval) | Require approval | The person loses access to Jira on the site. Their Atlassian account stays. | Project recommendation |
| [Sending issue notifications is logged](#issue-notifications-are-logged) | Log | The call emails the people or groups it names about an issue. | Project recommendation |
| [Registering or deleting webhooks needs approval](#webhook-registration-needs-approval) | Require approval | A webhook sends issue data to the URL it names whenever its events happen. Deleting one stops the app hearing about changes. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Base URL

These paths follow `https://your-domain.atlassian.net`. An OAuth 2.0 app calls the same paths through `https://api.atlassian.com/ex/jira/{cloudId}`, so a runtime should match on what comes after that prefix.

### Scopes and permissions

- **A scope is not permission.** Atlassian: "the permissions held by the user an app is acting for always constrain the app, regardless of the app's scopes." Authorize the agent as a user with only the project permissions it needs. *(Atlassian, [OAuth 2.0 apps](https://developer.atlassian.com/cloud/jira/platform/oauth-2-3lo-apps/))*
- **Ask only for the scopes the agent's calls need.** `write:jira-work` includes deleting issues, and `manage:jira-configuration` allows Jira administration such as creating projects. Atlassian recommends classic scopes and listing the operations your app uses first. *(Provider recommendation, [scopes](https://developer.atlassian.com/cloud/jira/platform/scopes-for-oauth-2-3LO-and-forge-apps/))*
- **Store refresh tokens securely and replace them each time.** Rotating refresh tokens are single use: each new one disables the one before. They expire after 90 days unused. *(Atlassian, [OAuth 2.0 apps](https://developer.atlassian.com/cloud/jira/platform/oauth-2-3lo-apps/))*

### Rate limits

Jira answers `429` when a limit is passed. Wait at least the `Retry-After` value, back off exponentially with jitter, cap the retries, and retry only idempotent calls. Atlassian says the limits may change, so don't hard-code them. *(Provider recommendation, [rate limiting](https://developer.atlassian.com/cloud/jira/platform/rate-limiting/))*

### Comments

A comment without `visibility` can be read by everyone who can see the issue. Have the agent set `visibility` to a role or group when it writes something only some people should read.

## What these policies don't cover

- Creating, editing, assigning, transitioning and commenting on single issues. That is an agent's everyday work.
- Archiving projects, which Jira lets an admin restore.
- Workflow and screen configuration, which needs `manage:jira-configuration`. Don't grant that scope to an agent.

## Policies in detail

### `deleting-issues-needs-approval`

**Require approval.** Deleting an issue needs approval.

- **Calls:** `DELETE /rest/api/3/issue/{issueIdOrKey}`
- **Why:** The issue goes for everyone, and with deleteSubtasks so do its subtasks. The API has no call to restore it.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Delete issue](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/): Deletes an issue. An issue cannot be deleted if it has one or more subtasks unless deleteSubtasks is set, which deletes them with it.

### `bulk-issue-deletes-are-denied`

**Deny.** Bulk issue deletes are denied.

- **Calls:** `POST /rest/api/3/bulk/issues/delete`
- **Why:** One call deletes up to 1,000 issues. A person should do that in Jira, where they can see what they are deleting.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Bulk delete issues](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-bulk-operations/): You can delete up to 1,000 issues in a single operation.

### `bulk-issue-changes-need-approval`

**Require approval.** Bulk edits, moves and transitions need approval.

- **Calls:** `POST /rest/api/3/bulk/issues/fields`, `POST /rest/api/3/bulk/issues/move`, `POST /rest/api/3/bulk/issues/transition`
- **Why:** One call changes up to 1,000 issues, and moving issues between projects can change who can see them.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Bulk operations](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-bulk-operations/): Bulk edit, move and transition each take up to 1,000 issues in one request.

### `deleting-projects-needs-approval`

**Require approval.** Deleting a project needs approval.

- **Calls:** `DELETE /rest/api/3/project/{projectIdOrKey}`, `POST /rest/api/3/project/{projectIdOrKey}/delete`
- **Why:** A project holds all of its issues, boards and settings, and every person working in it loses them.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Delete project](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-projects/): Deletes a project. Needs the Administer Jira global permission.

### `permission-scheme-changes-need-approval`

**Require approval.** Changing permission schemes needs approval.

- **Calls:** `POST /rest/api/3/permissionscheme`, `PUT /rest/api/3/permissionscheme/{schemeId}`, `DELETE /rest/api/3/permissionscheme/{schemeId}`, `POST /rest/api/3/permissionscheme/{schemeId}/permission`, `DELETE /rest/api/3/permissionscheme/{schemeId}/permission/{permissionId}`
- **Why:** A permission scheme decides who can browse, edit, delete and administer every project that uses it.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `issue-security-changes-need-approval`

**Require approval.** Changing issue security needs approval.

- **Calls:** `PUT /rest/api/3/issuesecurityschemes/{id}`, `DELETE /rest/api/3/issuesecurityschemes/{schemeId}`, `PUT /rest/api/3/issuesecurityschemes/project`, `PUT /rest/api/3/issuesecurityschemes/{schemeId}/level/{levelId}/member`, `DELETE /rest/api/3/issuesecurityschemes/{schemeId}/level/{levelId}/member/{memberId}`, `DELETE /rest/api/3/issuesecurityschemes/{schemeId}/level/{levelId}`
- **Why:** Issue security levels hide issues from everyone outside them. Changing a scheme or its members can expose confidential issues or hide them from the people working on them.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `access-changes-need-approval`

**Require approval.** Changing group membership or project roles needs approval.

- **Calls:** `POST /rest/api/3/group/user`, `DELETE /rest/api/3/group/user`, `POST /rest/api/3/project/{projectIdOrKey}/role/{id}`, `PUT /rest/api/3/project/{projectIdOrKey}/role/{id}`, `DELETE /rest/api/3/project/{projectIdOrKey}/role/{id}`
- **Why:** Groups and project roles carry permissions, so adding someone gives them access, and removing someone takes it away.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `deleting-users-needs-approval`

**Require approval.** Removing a user from Jira needs approval.

- **Calls:** `DELETE /rest/api/3/user`
- **Why:** The person loses access to Jira on the site. Their Atlassian account stays.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Delete user](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-users/): The user is removed from Jira's user base. This operation does not delete the user's Atlassian account.

### `issue-notifications-are-logged`

**Log.** Sending issue notifications is logged.

- **Calls:** `POST /rest/api/3/issue/{issueIdOrKey}/notify`
- **Why:** The call emails the people or groups it names about an issue.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Send notification for issue](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/): Creates an email notification for an issue and adds it to the mail queue.

### `webhook-registration-needs-approval`

**Require approval.** Registering or deleting webhooks needs approval.

- **Calls:** `POST /rest/api/3/webhook`, `DELETE /rest/api/3/webhook`
- **Why:** A webhook sends issue data to the URL it names whenever its events happen. Deleting one stops the app hearing about changes.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Register dynamic webhooks](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-webhooks/): Registers webhooks. Only Connect and OAuth 2.0 apps can use this operation.

## Official sources

- [Jira Cloud REST API v3](https://developer.atlassian.com/cloud/jira/platform/rest/v3/intro/)
- [OAuth 2.0 (3LO) apps](https://developer.atlassian.com/cloud/jira/platform/oauth-2-3lo-apps/)
- [Scopes](https://developer.atlassian.com/cloud/jira/platform/scopes-for-oauth-2-3LO-and-forge-apps/)
- [Rate limiting](https://developer.atlassian.com/cloud/jira/platform/rate-limiting/)
- [Permissions overview](https://support.atlassian.com/jira-cloud-administration/docs/permissions-overview/)
- [OpenAPI spec](https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json)

Reviewed 2026-12-10.
