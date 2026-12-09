# Notion

The policies in [policies/notion.yaml](../policies/notion.yaml) hold moving pages and blocks to the trash, moving pages, and changing a data source's properties for a person's approval, and log comments. This page covers what Notion's docs say that a per-call policy can't enforce.

## Policies

[policies/notion.yaml](../policies/notion.yaml) has 6 policies. "Swytchcode default" means Notion doesn't ask for this rule itself: we chose it, and the link shows what in Notion's docs it rests on.

- **`trashing-pages-needs-approval`** (needs approval). Moving pages to the trash needs approval. Swytchcode default. [Trash a page](https://developers.notion.com/reference/archive-a-page): To trash a page, send an Update page request with in_trash set to true. To restore it, set in_trash to false.
- **`archiving-pages-needs-approval`** (needs approval). Archiving pages needs approval. Swytchcode default. The spec lists archived without describing it. Earlier Notion API versions used archived for what in_trash does now, and the API still accepts it.
- **`deleting-blocks-needs-approval`** (needs approval). Deleting blocks needs approval. Swytchcode default. [Delete a block](https://developers.notion.com/reference/delete-a-block): Sets a block, including a page block, to in_trash true. In the Notion app this moves it to the Trash, where it can still be restored.
- **`moving-pages-needs-approval`** (needs approval). Moving pages to another parent needs approval. Swytchcode default. A page under a new parent can become visible to the people who can see that parent.
- **`schema-changes-need-approval`** (needs approval). Changing a data source's properties needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`comments-are-logged`** (logged). Comments are logged. Swytchcode default. No provider page states this risk directly. It follows from what the call does.

## Access

- **Share only the pages and databases the agent needs with its connection.** A Notion connection can only reach content that has been shared with it. This is the first limit; the policies come after it. *(Notion's access model)*
- **Turn off the connection capabilities the agent doesn't need**, such as inserting content or reading user email addresses. *(Notion's access model)*

## Rate limits

Notion returns `429` with a `Retry-After` header when a connection sends too many requests. Wait that long before retrying.

## Bulk edits

The API changes one page or block per call, so policies can't see how many pages an agent is changing. If the agent edits many pages, have it show the plan first, or add a `log` policy to `PATCH /v1/pages/{page_id}` in your project to see how often it happens.

## What these policies don't cover

- Sharing pages. Notion's public API doesn't change page permissions.
- Writing page content (`PATCH /v1/blocks/{block_id}/children`, `PATCH /v1/pages/{page_id}/markdown`). Add a `log` policy in your project if you want a record.

## Sources

- [Notion API reference](https://developers.notion.com/reference/intro)
- [Authorization](https://developers.notion.com/docs/authorization)
- [Connection capabilities](https://developers.notion.com/reference/capabilities)
- [Request limits](https://developers.notion.com/reference/request-limits)
- [Trash a page](https://developers.notion.com/reference/archive-a-page)

Reviewed 2026-12-09.
