# Google Workspace

**Status: planned. Guidance only, no machine-readable policies yet.** Google describes the Workspace APIs (Gmail, Drive, Calendar, Docs, Sheets, Chat) in discovery documents, not OpenAPI 3, and each API has its own base URL. Policy files are checked against an OpenAPI 3 spec, one per file, so each Workspace API will get its own file once there is a spec CI can check it against. Until then, this page lists what to set up.

## OAuth scopes and data use

- **Ask for the narrowest scope that works.** Google classes scopes as non-sensitive, sensitive or restricted. Gmail and Drive's broad scopes are restricted, and apps that use them go through extra verification and, for some, a security assessment. *(Google requirement for apps that use restricted scopes)*
- **Prefer file-level Drive access (`drive.file`) over access to the whole Drive** when it meets the use case. *(Google recommendation)*
- **Follow the Workspace API User Data and Developer Policy and the Limited Use rules.** They limit how data from Workspace APIs may be used, transferred and read by people, and they cover AI and agent use. These bind the app's developer; a per-call policy can't enforce them. *(Google requirement)*
- **Encrypt stored tokens and delete user data the app no longer needs.** *(Google requirement for restricted scopes)*

## Calls to hold for approval

Once there is a policy file, these are the candidates. Until then, hold them in your own project:

| Risk | Gmail | Drive | Calendar |
|---|---|---|---|
| Sending in someone's name | `messages.send`, `drafts.send` | | `events.insert` and `events.update` with `sendUpdates=all` |
| Forwarding mail away | `settings.forwardingAddresses.create`, `settings.filters.create`, `settings.updateAutoForwarding` | | |
| Sharing | | `permissions.create`, `permissions.update` | `acl.insert` |
| Deleting for good | `messages.delete`, `messages.batchDelete` | `files.delete`, `files.emptyTrash` | `calendars.delete` |

Moving to the trash (`messages.trash`, `files.update` with `trashed: true`) can be undone, and is a candidate for `log` rather than approval.

## Domain-wide delegation

A service account with domain-wide delegation can act as any user in the domain. Don't give an agent one. If you must, a Workspace administrator should limit it to the fewest scopes.

## Official sources

- [Workspace API User Data and Developer Policy](https://developers.google.com/workspace/workspace-api-user-data-developer-policy)
- [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy)
- [OAuth 2.0 scopes for Google APIs](https://developers.google.com/identity/protocols/oauth2/scopes)
- [Gmail API scopes](https://developers.google.com/workspace/gmail/api/auth/scopes)
- [Choose Drive API scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth)
- [Gmail API reference](https://developers.google.com/workspace/gmail/api/reference/rest)
- [Drive API reference](https://developers.google.com/workspace/drive/api/reference/rest)
- [Calendar API reference](https://developers.google.com/workspace/calendar/api/v3/reference)

Reviewed 2026-12-09.
