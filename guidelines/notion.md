# Notion

The policies in [providers/notion.yaml](../providers/notion.yaml) hold moving pages and blocks to the trash, moving pages, and changing a data source's properties for a person's approval, and log comments. This page covers what Notion's docs say that a per-call policy can't enforce.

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
