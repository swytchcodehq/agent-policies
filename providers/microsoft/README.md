# Microsoft Graph

Recommended safety policies for AI agents using Microsoft Graph. They are conservative starting points: review them and change what doesn't fit your application.

**Machine-readable rules:** [policies.yaml](policies.yaml), 15 policies, checked against the Microsoft Graph v1.0 OpenAPI description (`msgraph-metadata openapi v1.0`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Sending, replying to and forwarding email needs approval](#sending-mail-needs-approval) | Require approval | Mail goes out in a person's name to anyone, and can't be called back once delivered. | Project recommendation |
| [Creating, changing or deleting inbox rules needs approval](#mail-rule-changes-need-approval) | Require approval | A rule can forward or redirect every matching message to an outside address, or move and delete mail before the person sees it. | Project recommendation |
| [Changing mailbox settings needs approval](#mailbox-settings-need-approval) | Require approval | Mailbox settings include automatic replies, which answer everyone who writes, and the time zone and working hours others plan meetings by. | Project recommendation |
| [Agents can't permanently delete mail or files](#no-permanent-deletes) | Deny | Permanently deleted messages can't be opened in Outlook, and permanently deleted files skip the recycle bin and can't be restored. | Project recommendation |
| [Sharing files and creating sharing links needs approval](#file-sharing-needs-approval) | Require approval | A sharing link can let anyone with the link open the file without signing in, and an invitation can reach people outside the organization. | Project recommendation |
| [Deleting files and folders needs approval](#file-deletion-needs-approval) | Require approval | Deleting a folder deletes everything in it for everyone it is shared with. Items go to the recycle bin, where they can be restored for a while. | Project recommendation |
| [Creating, changing, deleting and signing out users needs approval](#user-changes-need-approval) | Require approval | These calls create and remove accounts, can reset passwords or disable sign-in, and sign people out of every session. | Project recommendation |
| [Assigning directory roles and granting app permissions needs approval](#role-and-permission-grants-need-approval) | Require approval | A role or a permission grant can give a person or an app admin rights over the whole tenant. | Provider recommendation |
| [Agents can't add passwords or keys to apps](#no-app-credentials) | Deny | The new secret is returned in the response, so it lands in the agent's context, and it lets whoever holds it act as the app. | Project recommendation |
| [Changing or deleting app registrations needs approval](#app-registration-changes-need-approval) | Require approval | An app's settings include where sign-in tokens are sent, so a changed redirect address can hand tokens to someone else. | Project recommendation |
| [Adding group members or owners and deleting groups needs approval](#group-changes-need-approval) | Require approval | Group membership grants access to the group's mail, files, Teams and anything shared with the group. | Project recommendation |
| [Changing Conditional Access policies needs approval](#conditional-access-changes-need-approval) | Require approval | Conditional Access decides who must use multi-factor authentication and from where people can sign in. Loosening it opens the whole tenant. | Project recommendation |
| [Inviting guest users needs approval](#guest-invitations-need-approval) | Require approval | A guest from outside the organization gets an account in the tenant. | Project recommendation |
| [Posting Teams channel and chat messages needs approval](#chat-messages-need-approval) | Require approval | Messages go out in a person's name to everyone in the channel or chat. | Project recommendation |
| [Cancelling or deleting calendar events needs approval](#cancelling-meetings-needs-approval) | Require approval | Cancelling a meeting sends a cancellation to every attendee. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Permissions

- **Request the least privileged permissions that work.** Microsoft recommends delegated permissions, which act as a signed-in person, whenever they meet the app's needs. Application permissions act without anyone signed in, often across the whole tenant. *(Microsoft recommendation)*
- **Avoid tenant-wide application permissions such as `Mail.Send`, `Files.ReadWrite.All` and `Directory.ReadWrite.All` for an agent.** Where you need them, limit which mailboxes and sites the app can reach with the controls Exchange Online and SharePoint offer.
- **Admin consent is a decision for an administrator.** An agent should never be the one granting it. The `role-and-permission-grants-need-approval` policy holds the calls that grant it.

### Throttling

Graph returns `429` with a `Retry-After` header when you're throttled. Wait that long before retrying. Don't retry `sendMail` blindly after a timeout: the first attempt may have been sent.

## Paths with `/me` and `/users/{id}`

The same action has a `/me/...` path and a `/users/{user-id}/...` path, and the policies list both. Graph also lets you reach a mailbox through other paths, such as a message inside a named mail folder. Those paths aren't covered, so keep permissions narrow as well.

## What these policies don't cover

- The beta endpoint (`https://graph.microsoft.com/beta`), which has another spec.
- Batch requests (`POST /$batch`), which carry many calls in one. Hold or refuse `$batch` in your project if the agent doesn't need it.
- Creating drafts, events and files, which stay inside the account until sent or shared.

## Policies in detail

### `sending-mail-needs-approval`

**Require approval.** Sending, replying to and forwarding email needs approval.

- **Calls:** `POST /me/sendMail`, `POST /users/{user-id}/sendMail`, `POST /me/messages/{message-id}/send`, `POST /users/{user-id}/messages/{message-id}/send`, `POST /me/messages/{message-id}/reply`, `POST /users/{user-id}/messages/{message-id}/reply`, `POST /me/messages/{message-id}/replyAll`, `POST /users/{user-id}/messages/{message-id}/replyAll`, `POST /me/messages/{message-id}/forward`, `POST /users/{user-id}/messages/{message-id}/forward`
- **Why:** Mail goes out in a person's name to anyone, and can't be called back once delivered.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [user sendMail](https://learn.microsoft.com/en-us/graph/api/user-sendmail): Sends the message in the request body, and saves it in the Sent Items folder by default.

### `mail-rule-changes-need-approval`

**Require approval.** Creating, changing or deleting inbox rules needs approval.

- **Calls:** `POST /me/mailFolders/{mailFolder-id}/messageRules`, `PATCH /me/mailFolders/{mailFolder-id}/messageRules/{messageRule-id}`, `DELETE /me/mailFolders/{mailFolder-id}/messageRules/{messageRule-id}`, `POST /users/{user-id}/mailFolders/{mailFolder-id}/messageRules`, `PATCH /users/{user-id}/mailFolders/{mailFolder-id}/messageRules/{messageRule-id}`, `DELETE /users/{user-id}/mailFolders/{mailFolder-id}/messageRules/{messageRule-id}`
- **Why:** A rule can forward or redirect every matching message to an outside address, or move and delete mail before the person sees it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create rule](https://learn.microsoft.com/en-us/graph/api/mailfolder-post-messagerules), section "Example": A message rule's actions can forward matching messages to another address (forwardTo).

### `mailbox-settings-need-approval`

**Require approval.** Changing mailbox settings needs approval.

- **Calls:** `PATCH /me/mailboxSettings`, `PATCH /users/{user-id}/mailboxSettings`
- **Why:** Mailbox settings include automatic replies, which answer everyone who writes, and the time zone and working hours others plan meetings by.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `no-permanent-deletes`

**Deny.** Agents can't permanently delete mail or files.

- **Calls:** `POST /me/messages/{message-id}/permanentDelete`, `POST /users/{user-id}/messages/{message-id}/permanentDelete`, `POST /drives/{drive-id}/items/{driveItem-id}/permanentDelete`
- **Why:** Permanently deleted messages can't be opened in Outlook, and permanently deleted files skip the recycle bin and can't be restored.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Permanently delete a message](https://learn.microsoft.com/en-us/graph/api/message-permanentdelete), section "message permanentDelete": Email clients such as Outlook or Outlook on the web can't access permanently deleted items.
- **Source:** [Permanently delete a file or folder](https://learn.microsoft.com/en-us/graph/api/driveitem-permanentdelete), section "driveItem permanentDelete": Permanently deleted items aren't sent to the recycle bin and can't be restored afterward.

### `file-sharing-needs-approval`

**Require approval.** Sharing files and creating sharing links needs approval.

- **Calls:** `POST /drives/{drive-id}/items/{driveItem-id}/invite`, `POST /drives/{drive-id}/items/{driveItem-id}/createLink`
- **Why:** A sharing link can let anyone with the link open the file without signing in, and an invitation can reach people outside the organization.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a sharing link](https://learn.microsoft.com/en-us/graph/api/driveitem-createlink), section "Link scope": With the anonymous scope, anyone with the link has access without needing to sign in. An administrator may disable anonymous links.

### `file-deletion-needs-approval`

**Require approval.** Deleting files and folders needs approval.

- **Calls:** `DELETE /drives/{drive-id}/items/{driveItem-id}`
- **Why:** Deleting a folder deletes everything in it for everyone it is shared with. Items go to the recycle bin, where they can be restored for a while.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Permanently delete a file or folder](https://learn.microsoft.com/en-us/graph/api/driveitem-permanentdelete), section "driveItem permanentDelete": The Delete driveItem API sends the item to the recycle bin.

### `user-changes-need-approval`

**Require approval.** Creating, changing, deleting and signing out users needs approval.

- **Calls:** `POST /users`, `PATCH /users/{user-id}`, `DELETE /users/{user-id}`, `POST /users/{user-id}/revokeSignInSessions`
- **Why:** These calls create and remove accounts, can reset passwords or disable sign-in, and sign people out of every session.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Delete a user](https://learn.microsoft.com/en-us/graph/api/user-delete), section "user delete": A deleted user, with their mailbox and licences, can be restored within 30 days. After that it is permanently deleted.

### `role-and-permission-grants-need-approval`

**Require approval.** Assigning directory roles and granting app permissions needs approval.

- **Calls:** `POST /roleManagement/directory/roleAssignments`, `POST /directoryRoles/{directoryRole-id}/members/$ref`, `POST /servicePrincipals/{servicePrincipal-id}/appRoleAssignments`, `POST /servicePrincipals/{servicePrincipal-id}/appRoleAssignedTo`, `POST /oauth2PermissionGrants`
- **Why:** A role or a permission grant can give a person or an app admin rights over the whole tenant.
- **Basis:** Provider recommendation. Last checked 2026-12-09.
- **Source:** [Overview of Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-overview), section "Best practices for using Microsoft Graph permissions": Request the least privileged permissions an app needs. Application permissions work without a signed-in user.
- **Note:** Microsoft recommends least privilege. Holding role and permission grants for approval is Swytchcode's way of applying it to an agent.

### `no-app-credentials`

**Deny.** Agents can't add passwords or keys to apps.

- **Calls:** `POST /applications/{application-id}/addPassword`, `POST /applications/{application-id}/addKey`, `POST /servicePrincipals/{servicePrincipal-id}/addPassword`, `POST /servicePrincipals/{servicePrincipal-id}/addKey`
- **Why:** The new secret is returned in the response, so it lands in the agent's context, and it lets whoever holds it act as the app.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [application addPassword](https://learn.microsoft.com/en-us/graph/api/application-addpassword): Adds a strong password or secret to an application. The secretText in the response holds the generated secret.

### `app-registration-changes-need-approval`

**Require approval.** Changing or deleting app registrations needs approval.

- **Calls:** `PATCH /applications/{application-id}`, `DELETE /applications/{application-id}`
- **Why:** An app's settings include where sign-in tokens are sent, so a changed redirect address can hand tokens to someone else.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `group-changes-need-approval`

**Require approval.** Adding group members or owners and deleting groups needs approval.

- **Calls:** `POST /groups/{group-id}/members/$ref`, `POST /groups/{group-id}/owners/$ref`, `DELETE /groups/{group-id}`
- **Why:** Group membership grants access to the group's mail, files, Teams and anything shared with the group.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `conditional-access-changes-need-approval`

**Require approval.** Changing Conditional Access policies needs approval.

- **Calls:** `POST /identity/conditionalAccess/policies`, `PATCH /identity/conditionalAccess/policies/{conditionalAccessPolicy-id}`, `DELETE /identity/conditionalAccess/policies/{conditionalAccessPolicy-id}`
- **Why:** Conditional Access decides who must use multi-factor authentication and from where people can sign in. Loosening it opens the whole tenant.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create conditionalAccessPolicy](https://learn.microsoft.com/en-us/graph/api/conditionalaccessroot-post-policies): Creates a Conditional Access policy, which sets the conditions, such as multi-factor authentication, under which users can sign in.

### `guest-invitations-need-approval`

**Require approval.** Inviting guest users needs approval.

- **Calls:** `POST /invitations`
- **Why:** A guest from outside the organization gets an account in the tenant.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `chat-messages-need-approval`

**Require approval.** Posting Teams channel and chat messages needs approval.

- **Calls:** `POST /teams/{team-id}/channels/{channel-id}/messages`, `POST /chats/{chat-id}/messages`
- **Why:** Messages go out in a person's name to everyone in the channel or chat.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `cancelling-meetings-needs-approval`

**Require approval.** Cancelling or deleting calendar events needs approval.

- **Calls:** `POST /me/events/{event-id}/cancel`, `POST /users/{user-id}/events/{event-id}/cancel`, `DELETE /me/events/{event-id}`, `DELETE /users/{user-id}/events/{event-id}`
- **Why:** Cancelling a meeting sends a cancellation to every attendee.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

## Official sources

- [Overview of Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-overview)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Best practices for using Microsoft Graph](https://learn.microsoft.com/en-us/graph/best-practices-concept)
- [Microsoft Graph throttling guidance](https://learn.microsoft.com/en-us/graph/throttling)
- [Least privileged access](https://learn.microsoft.com/en-us/entra/identity-platform/secure-least-privileged-access)

Reviewed 2026-12-09.
