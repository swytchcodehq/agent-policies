# Discord

Recommended safety policies for AI agents using the Discord REST API (v10) as a bot: servers, members, roles, channels, messages, webhooks and invites. They are conservative starting points: review them and change what doesn't fit your server.

**Machine-readable rules:** [policies.yaml](policies.yaml), 14 policies, checked against Discord's official OpenAPI spec (`discord-api-spec`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Banning a member needs approval](#bans-need-approval) | Require approval | A ban removes the person from the server and stops them rejoining, and can delete their recent messages. | Project recommendation |
| [Bulk bans are denied](#bulk-bans-are-denied) | Deny | One call bans up to 200 people. Removing that many members is a decision for a moderator, made outside the agent. | Project recommendation |
| [Pruning members is denied](#pruning-members-is-denied) | Deny | A prune removes every member who has been inactive for the chosen number of days, in one call. | Project recommendation |
| [Removing a member needs approval](#kicking-members-needs-approval) | Require approval | The person loses access to the server and its channels until someone invites them back. | Project recommendation |
| [Changing a member's roles, timeout or voice state needs approval](#member-changes-need-approval) | Require approval | One call can time a member out, mute them, move them, rename them or change their roles, and with them what they can do. | Project recommendation |
| [Creating, changing or deleting roles and channel permissions needs approval](#role-and-permission-changes-need-approval) | Require approval | Roles and permission overwrites decide who can read, post, moderate or administer. One role with Administrator bypasses every channel's overwrites. | Project recommendation |
| [Deleting a channel needs approval](#deleting-channels-needs-approval) | Require approval | The channel goes for everyone who uses it, and the API has no call to bring it back. | Project recommendation |
| [Deleting many messages at once needs approval](#bulk-message-deletes-need-approval) | Require approval | One call deletes up to 100 messages, usually other people's. | Project recommendation |
| [Opening a direct message with a user is logged](#opening-dms-is-logged) | Log | A DM reaches a person outside the server's channels, where moderators can't see it. | Project recommendation |
| [Creating, changing or deleting webhooks needs approval](#webhook-changes-need-approval) | Require approval | Anyone with a webhook's URL can post into its channel without signing in, under any name and avatar. | Project recommendation |
| [Creating invites is logged](#invites-are-logged) | Log | An invite lets people outside the server join it, for as long and as many times as the invite allows. | Project recommendation |
| [Changing server settings needs approval](#server-settings-need-approval) | Require approval | Server settings include the verification level new members must meet, the explicit content filter and the channels for rules and system messages. | Project recommendation |
| [Changing or deleting AutoMod rules needs approval](#automod-changes-need-approval) | Require approval | AutoMod rules are the server's own protection against spam and abuse; changing them can switch that protection off. | Project recommendation |
| [Removing an integration needs approval](#removing-integrations-needs-approval) | Require approval | Removing an integration takes a bot or connected service out of the server. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Bot token and permissions

- **Keep the bot token out of the agent's prompt and logs.** Anyone with it can act as the bot. *(Project recommendation)*
- **Invite the bot with only the permissions it needs, and never Administrator.** Administrator bypasses every channel's permission overwrites. *(Project recommendation, [permissions](https://discord.com/developers/docs/topics/permissions))*
- **Put the bot's role low in the role list.** A bot can only kick, ban and rename members whose highest role is below its own, and can only grant roles below its own. *(Discord's permission hierarchy)*
- Permissions such as Ban Members and Manage Roles need the bot owner's account to use two-factor authentication in servers that require it. *(Provider requirement, [permissions](https://discord.com/developers/docs/topics/permissions))*

### Users

- **Act for a user only with their consent, and only with the OAuth2 scopes they granted.** The `guilds.join` scope lets a bot add a user to a server it is already in; use it only for servers the user chose. *(Project recommendation, [OAuth2](https://discord.com/developers/docs/topics/oauth2))*
- **Follow the Discord Developer Policy** on consent, data use and messaging. It binds the bot's developer; a per-call policy can't enforce it.

### Rate limits

- **Read the limits from the response headers** (`X-RateLimit-Remaining`, `X-RateLimit-Reset-After`, `X-RateLimit-Bucket`) and wait for `Retry-After` on a `429`. Discord says limits "should not be hard coded into your app". *(Provider recommendation, [rate limits](https://discord.com/developers/docs/topics/rate-limits))*
- **Stop on repeated errors.** 10,000 requests that end in 401, 403 or 429 within 10 minutes get the bot's IP temporarily blocked. *(Provider requirement, [rate limits](https://discord.com/developers/docs/topics/rate-limits))*

## What these policies don't cover

- Sending messages in channels (`POST /channels/{channel_id}/messages`). It is what most bots are for. Add a `log` policy in your project if you want a record.
- Deleting one message (`DELETE /channels/{channel_id}/messages/{message_id}`), a normal moderation step.
- Interactions and slash commands, which reply to a user who asked.
- What the Gateway receives. Policies cover REST calls only, so reading message content through the Gateway, and the privileged intents it needs, are outside them.

## Policies in detail

### `bans-need-approval`

**Require approval.** Banning a member needs approval.

- **Calls:** `PUT /guilds/{guild_id}/bans/{user_id}`
- **Why:** A ban removes the person from the server and stops them rejoining, and can delete their recent messages.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Create Guild Ban](https://discord.com/developers/docs/resources/guild): Bans the user and can delete up to 7 days of their previous messages.

### `bulk-bans-are-denied`

**Deny.** Bulk bans are denied.

- **Calls:** `POST /guilds/{guild_id}/bulk-ban`
- **Why:** One call bans up to 200 people. Removing that many members is a decision for a moderator, made outside the agent.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Bulk Guild Ban](https://discord.com/developers/docs/resources/guild): Bans up to 200 users at once, optionally deleting their previous messages.

### `pruning-members-is-denied`

**Deny.** Pruning members is denied.

- **Calls:** `POST /guilds/{guild_id}/prune`
- **Why:** A prune removes every member who has been inactive for the chosen number of days, in one call.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Begin Guild Prune](https://discord.com/developers/docs/resources/guild): Removes members who have been inactive for the number of days given, 7 by default.

### `kicking-members-needs-approval`

**Require approval.** Removing a member needs approval.

- **Calls:** `DELETE /guilds/{guild_id}/members/{user_id}`
- **Why:** The person loses access to the server and its channels until someone invites them back.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Permissions: permission hierarchy](https://discord.com/developers/docs/topics/permissions): A bot can kick only users whose highest role is lower than its own; anyone below it can be removed.

### `member-changes-need-approval`

**Require approval.** Changing a member's roles, timeout or voice state needs approval.

- **Calls:** `PATCH /guilds/{guild_id}/members/{user_id}`, `PUT /guilds/{guild_id}/members/{user_id}/roles/{role_id}`
- **Why:** One call can time a member out, mute them, move them, rename them or change their roles, and with them what they can do.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.
- **Note:** `communication_disabled_until` is how a timeout is set.

### `role-and-permission-changes-need-approval`

**Require approval.** Creating, changing or deleting roles and channel permissions needs approval.

- **Calls:** `POST /guilds/{guild_id}/roles`, `PATCH /guilds/{guild_id}/roles`, `PATCH /guilds/{guild_id}/roles/{role_id}`, `DELETE /guilds/{guild_id}/roles/{role_id}`, `PUT /channels/{channel_id}/permissions/{overwrite_id}`, `DELETE /channels/{channel_id}/permissions/{overwrite_id}`
- **Why:** Roles and permission overwrites decide who can read, post, moderate or administer. One role with Administrator bypasses every channel's overwrites.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Permissions](https://discord.com/developers/docs/topics/permissions): Administrator "allows all permissions and bypasses channel permission overwrites". A bot can grant roles below its own highest role.

### `deleting-channels-needs-approval`

**Require approval.** Deleting a channel needs approval.

- **Calls:** `DELETE /channels/{channel_id}`
- **Why:** The channel goes for everyone who uses it, and the API has no call to bring it back.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `bulk-message-deletes-need-approval`

**Require approval.** Deleting many messages at once needs approval.

- **Calls:** `POST /channels/{channel_id}/messages/bulk-delete`
- **Why:** One call deletes up to 100 messages, usually other people's.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Bulk Delete Messages](https://discord.com/developers/docs/resources/message): Deletes 2 to 100 messages at once, none older than two weeks.

### `opening-dms-is-logged`

**Log.** Opening a direct message with a user is logged.

- **Calls:** `POST /users/@me/channels`
- **Why:** A DM reaches a person outside the server's channels, where moderators can't see it.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `webhook-changes-need-approval`

**Require approval.** Creating, changing or deleting webhooks needs approval.

- **Calls:** `POST /channels/{channel_id}/webhooks`, `PATCH /webhooks/{webhook_id}`, `DELETE /webhooks/{webhook_id}`
- **Why:** Anyone with a webhook's URL can post into its channel without signing in, under any name and avatar.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Webhook resource](https://discord.com/developers/docs/resources/webhook): Calls made with a webhook's token, including posting with it, don't require authentication.

### `invites-are-logged`

**Log.** Creating invites is logged.

- **Calls:** `POST /channels/{channel_id}/invites`
- **Why:** An invite lets people outside the server join it, for as long and as many times as the invite allows.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `server-settings-need-approval`

**Require approval.** Changing server settings needs approval.

- **Calls:** `PATCH /guilds/{guild_id}`
- **Why:** Server settings include the verification level new members must meet, the explicit content filter and the channels for rules and system messages.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `automod-changes-need-approval`

**Require approval.** Changing or deleting AutoMod rules needs approval.

- **Calls:** `PATCH /guilds/{guild_id}/auto-moderation/rules/{rule_id}`, `DELETE /guilds/{guild_id}/auto-moderation/rules/{rule_id}`
- **Why:** AutoMod rules are the server's own protection against spam and abuse; changing them can switch that protection off.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `removing-integrations-needs-approval`

**Require approval.** Removing an integration needs approval.

- **Calls:** `DELETE /guilds/{guild_id}/integrations/{integration_id}`
- **Why:** Removing an integration takes a bot or connected service out of the server.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

## Official sources

- [Discord developer docs](https://discord.com/developers/docs/intro)
- [Discord Developer Policy](https://support-dev.discord.com/hc/en-us/articles/8563934450327-Discord-Developer-Policy)
- [Discord Developer Terms of Service](https://support-dev.discord.com/hc/en-us/articles/8562894815383-Discord-Developer-Terms-of-Service)
- [OAuth2](https://discord.com/developers/docs/topics/oauth2)
- [Permissions](https://discord.com/developers/docs/topics/permissions)
- [Rate limits](https://discord.com/developers/docs/topics/rate-limits)
- [Guild resource](https://discord.com/developers/docs/resources/guild)
- [Discord API spec](https://github.com/discord/discord-api-spec)

Reviewed 2026-12-10.
