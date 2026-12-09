# Microsoft Graph (Microsoft 365)

The policies in [policies/microsoft.yaml](../policies/microsoft.yaml) cover Microsoft Graph v1.0. They block permanent deletes and new app credentials, and hold sending mail and chat messages, inbox rules, sharing, user and group changes, role and permission grants, and Conditional Access for a person's approval. This page covers what Microsoft recommends that a per-call policy can't enforce.

## Policies

[policies/microsoft.yaml](../policies/microsoft.yaml) has 15 policies. "Swytchcode default" means Microsoft doesn't ask for this rule itself: we chose it, and the link shows what in Microsoft's docs it rests on.

- **`sending-mail-needs-approval`** (needs approval). Sending, replying to and forwarding email needs approval. Swytchcode default. [user sendMail](https://learn.microsoft.com/en-us/graph/api/user-sendmail): Sends the message in the request body, and saves it in the Sent Items folder by default.
- **`mail-rule-changes-need-approval`** (needs approval). Creating, changing or deleting inbox rules needs approval. Swytchcode default. [Create rule](https://learn.microsoft.com/en-us/graph/api/mailfolder-post-messagerules): A message rule's actions can forward matching messages to another address (forwardTo).
- **`mailbox-settings-need-approval`** (needs approval). Changing mailbox settings needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`no-permanent-deletes`** (blocked). Agents can't permanently delete mail or files. Swytchcode default. [Permanently delete a message](https://learn.microsoft.com/en-us/graph/api/message-permanentdelete): Email clients such as Outlook or Outlook on the web can't access permanently deleted items. [Permanently delete a file or folder](https://learn.microsoft.com/en-us/graph/api/driveitem-permanentdelete): Permanently deleted items aren't sent to the recycle bin and can't be restored afterward.
- **`file-sharing-needs-approval`** (needs approval). Sharing files and creating sharing links needs approval. Swytchcode default. [Create a sharing link](https://learn.microsoft.com/en-us/graph/api/driveitem-createlink): With the anonymous scope, anyone with the link has access without needing to sign in. An administrator may disable anonymous links.
- **`file-deletion-needs-approval`** (needs approval). Deleting files and folders needs approval. Swytchcode default. [Permanently delete a file or folder](https://learn.microsoft.com/en-us/graph/api/driveitem-permanentdelete): The Delete driveItem API sends the item to the recycle bin.
- **`user-changes-need-approval`** (needs approval). Creating, changing, deleting and signing out users needs approval. Swytchcode default. [Delete a user](https://learn.microsoft.com/en-us/graph/api/user-delete): A deleted user, with their mailbox and licences, can be restored within 30 days. After that it is permanently deleted.
- **`role-and-permission-grants-need-approval`** (needs approval). Assigning directory roles and granting app permissions needs approval. Microsoft recommends this. [Overview of Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-overview): Request the least privileged permissions an app needs. Application permissions work without a signed-in user. Microsoft recommends least privilege. Holding role and permission grants for approval is Swytchcode's way of applying it to an agent.
- **`no-app-credentials`** (blocked). Agents can't add passwords or keys to apps. Swytchcode default. [application addPassword](https://learn.microsoft.com/en-us/graph/api/application-addpassword): Adds a strong password or secret to an application. The secretText in the response holds the generated secret.
- **`app-registration-changes-need-approval`** (needs approval). Changing or deleting app registrations needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`group-changes-need-approval`** (needs approval). Adding group members or owners and deleting groups needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`conditional-access-changes-need-approval`** (needs approval). Changing Conditional Access policies needs approval. Swytchcode default. [Create conditionalAccessPolicy](https://learn.microsoft.com/en-us/graph/api/conditionalaccessroot-post-policies): Creates a Conditional Access policy, which sets the conditions, such as multi-factor authentication, under which users can sign in.
- **`guest-invitations-need-approval`** (needs approval). Inviting guest users needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`chat-messages-need-approval`** (needs approval). Posting Teams channel and chat messages needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`cancelling-meetings-needs-approval`** (needs approval). Cancelling or deleting calendar events needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.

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
