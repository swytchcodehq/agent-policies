# HubSpot

**Status: planned. Guidance only, no machine-readable policies yet.** HubSpot publishes a separate OpenAPI spec for each API (contacts, companies, deals, marketing emails and so on), and a policy file is checked against one spec. A HubSpot file needs either one spec covering the APIs it names, or files split by API.

## Access

- **Give the app only the scopes it needs**, such as `crm.objects.contacts.read` without `.write` if the agent only reads.
- **Use a separate private app or OAuth app for the agent**, so its access can be revoked without breaking other integrations.

## Consent

HubSpot tracks each contact's subscription and communication preferences. An agent must not send marketing email, or change a contact's subscription status, against those preferences. Laws such as GDPR and CAN-SPAM apply to the sender, not to HubSpot.

## Calls to hold for approval

Candidates for a future file, to hold in your own project until then:

- Deleting and merging records: `DELETE /crm/v3/objects/{objectType}/{objectId}`, `POST /crm/v3/objects/{objectType}/batch/archive`, `POST /crm/v3/objects/{objectType}/merge`.
- Permanent GDPR deletion: `POST /crm/v3/objects/contacts/gdpr-delete`.
- Batch updates: `POST /crm/v3/objects/{objectType}/batch/update`.
- Sending marketing email and changing subscription status.

## Rate limits

HubSpot limits requests per app and per account, with separate limits for search. Back off on `429`.

## Official sources

- [Understanding the CRM](https://developers.hubspot.com/docs/api-reference/latest/crm/understanding-the-crm)
- [Authentication](https://developers.hubspot.com/docs/apps/legacy-apps/authentication/intro-to-auth)
- [API usage guidelines and limits](https://developers.hubspot.com/docs/developer-tooling/platform/usage-guidelines)
- [Webhooks API](https://developers.hubspot.com/docs/api/webhooks)
- [HubSpot public API spec collection](https://github.com/HubSpot/HubSpot-public-api-spec-collection)

Reviewed 2026-12-09.
