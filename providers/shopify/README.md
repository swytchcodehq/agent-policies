# Shopify

**Status: guidance only, no machine-readable policies yet.** Shopify's Admin API is GraphQL: every call is `POST /admin/api/{version}/graphql.json`, and what it does is in the query text, such as `mutation { refundCreate(...) }`. A policy file matches only the method, path and body fields, so it can't tell a refund from a product query. The REST Admin API, which a file could match, is legacy: "Starting April 1, 2025, all new public apps must be built exclusively with the GraphQL Admin API." A Shopify file needs a format that can match GraphQL operations.

## Access scopes

- **Ask only for the scopes the agent needs.** Shopify: "Request only the data your app needs to function." A write scope also grants read access to the same resource. *(Provider recommendation, [access scopes](https://shopify.dev/docs/api/usage/access-scopes))*
- **`read_all_orders` extends whichever order scope the app has** to older orders. Leave it out unless the agent needs order history. *(Provider documentation)*

## Protected customer data

Customer names, addresses, phone numbers and emails are protected customer data. Apps don't get them by default, and public apps need Shopify's review to access them. That review is separate from scope approval: "Protected customer data is reviewed separately, and that review isn't scope approval." Ask only for the fields the agent needs. *(Provider requirement, [protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data))*

## Mutations to hold for approval

Until there is a file, hold these in your own project:

| Risk | Mutations |
|---|---|
| Money leaves the store | `refundCreate` |
| Can't be undone | `orderCancel`, `productDelete`, `customerDelete` |
| Changes what customers pay or see | `productVariantsBulkUpdate` (prices), `discountCodeBasicCreate`, `inventorySetQuantities` |
| Ships goods | `fulfillmentCreate` |
| Changes the storefront | `themePublish`, `themeDelete` |

`refundCreate` requires an idempotency key as of API version 2026-04, so a retry can't refund twice.

## Rate limits

The GraphQL Admin API limits by query cost, not request count. Each app and store has a bucket of points (2,000 on standard plans, refilling at 100 a second), and a single query can cost at most 1,000. Read `extensions.cost` in each response and slow down before the bucket is empty. *(Provider documentation, [API limits](https://shopify.dev/docs/api/usage/limits))*

## Webhooks

- **Verify `X-Shopify-Hmac-SHA256`** against the raw body with the app's client secret. Shopify: "Always verify HMAC before trusting payload contents." *(Provider recommendation, [webhooks](https://shopify.dev/docs/apps/build/webhooks/subscribe/https))*
- **Expect duplicates.** Skip deliveries whose `X-Shopify-Webhook-Id` you have already handled. Shopify retries a failed delivery 8 times over 4 hours.

## Versions

Shopify releases an API version every quarter, named by date (`2026-04`), and supports each for at least 12 months. Pin the version in the path. *([Versioning](https://shopify.dev/docs/api/usage/versioning))*

## Official sources

- [Access scopes](https://shopify.dev/docs/api/usage/access-scopes)
- [Protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data)
- [API limits](https://shopify.dev/docs/api/usage/limits)
- [Webhooks over HTTPS](https://shopify.dev/docs/apps/build/webhooks/subscribe/https)
- [GraphQL Admin API](https://shopify.dev/docs/api/admin-graphql)
- [REST Admin API (legacy)](https://shopify.dev/docs/api/admin-rest)
- [API versioning](https://shopify.dev/docs/api/usage/versioning)

Reviewed 2026-12-10.
