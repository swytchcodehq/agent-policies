# Notion

Recommended safety policies for AI agents using the Notion API. They are conservative starting points: review them and change what doesn't fit your application.

**Machine-readable rules:** [policies.yaml](policies.yaml), 6 policies, checked against the OpenAPI spec in Notion's official MCP server (`notion-mcp-server notion-openapi 2.0.0`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Moving pages to the trash needs approval](#trashing-pages-needs-approval) | Require approval | A trashed page disappears for everyone who uses it, along with every page inside it, until someone restores it. | Project recommendation |
| [Archiving pages needs approval](#archiving-pages-needs-approval) | Require approval | The older archived field moves a page to the trash just like in_trash does. | Project recommendation |
| [Deleting blocks needs approval](#deleting-blocks-needs-approval) | Require approval | Deleting a block moves it to the trash, and a block can be a whole page with everything inside it. | Project recommendation |
| [Moving pages to another parent needs approval](#moving-pages-needs-approval) | Require approval | A page under a new parent can become visible to the people who can see that parent, and disappears from where its readers look for it. | Project recommendation |
| [Changing a data source's properties needs approval](#schema-changes-need-approval) | Require approval | Removing or retyping a property changes or drops that value on every page in the data source. | Project recommendation |
| [Comments are logged](#comments-are-logged) | Log | Comments are seen by everyone who can see the page and can notify people mentioned in them. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Access

- **Share only the pages and databases the agent needs with its connection.** A Notion connection can only reach content that has been shared with it. This is the first limit; the policies come after it. *(Notion's access model)*
- **Turn off the connection capabilities the agent doesn't need**, such as inserting content or reading user email addresses. *(Notion's access model)*

### Rate limits

Notion returns `429` with a `Retry-After` header when a connection sends too many requests. Wait that long before retrying.

### Bulk edits

The API changes one page or block per call, so policies can't see how many pages an agent is changing. If the agent edits many pages, have it show the plan first, or add a `log` policy to `PATCH /v1/pages/{page_id}` in your project to see how often it happens.

## What these policies don't cover

- Sharing pages. Notion's public API doesn't change page permissions.
- Writing page content (`PATCH /v1/blocks/{block_id}/children`, `PATCH /v1/pages/{page_id}/markdown`). Add a `log` policy in your project if you want a record.

## Policies in detail

### `trashing-pages-needs-approval`

**Require approval.** Moving pages to the trash needs approval.

- **Calls:** `PATCH /v1/pages/{page_id}`
- **When:** `in_trash` is true
- **Why:** A trashed page disappears for everyone who uses it, along with every page inside it, until someone restores it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Trash a page](https://developers.notion.com/reference/archive-a-page): To trash a page, send an Update page request with in_trash set to true. To restore it, set in_trash to false.

### `archiving-pages-needs-approval`

**Require approval.** Archiving pages needs approval.

- **Calls:** `PATCH /v1/pages/{page_id}`
- **When:** `archived` is true
- **Why:** The older archived field moves a page to the trash just like in_trash does.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.
- **Note:** The spec lists archived without describing it. Earlier Notion API versions used archived for what in_trash does now, and the API still accepts it.

### `deleting-blocks-needs-approval`

**Require approval.** Deleting blocks needs approval.

- **Calls:** `DELETE /v1/blocks/{block_id}`
- **Why:** Deleting a block moves it to the trash, and a block can be a whole page with everything inside it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Delete a block](https://developers.notion.com/reference/delete-a-block): Sets a block, including a page block, to in_trash true. In the Notion app this moves it to the Trash, where it can still be restored.

### `moving-pages-needs-approval`

**Require approval.** Moving pages to another parent needs approval.

- **Calls:** `POST /v1/pages/{page_id}/move`
- **Why:** A page under a new parent can become visible to the people who can see that parent, and disappears from where its readers look for it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.
- **Note:** A page under a new parent can become visible to the people who can see that parent.

### `schema-changes-need-approval`

**Require approval.** Changing a data source's properties needs approval.

- **Calls:** `PATCH /v1/data_sources/{data_source_id}`
- **Why:** Removing or retyping a property changes or drops that value on every page in the data source.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `comments-are-logged`

**Log.** Comments are logged.

- **Calls:** `POST /v1/comments`
- **Why:** Comments are seen by everyone who can see the page and can notify people mentioned in them.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

## Official sources

- [Notion API reference](https://developers.notion.com/reference/intro)
- [Authorization](https://developers.notion.com/docs/authorization)
- [Connection capabilities](https://developers.notion.com/reference/capabilities)
- [Request limits](https://developers.notion.com/reference/request-limits)
- [Trash a page](https://developers.notion.com/reference/archive-a-page)

Reviewed 2026-12-09.
