# HubSpot

Recommended safety policies for AI agents using HubSpot's CRM and marketing APIs: records, imports, exports, subscriptions and email. They are conservative starting points: review them and change what doesn't fit your account.

**Machine-readable rules:** [policies.yaml](policies.yaml), 12 policies, checked against HubSpot's official OpenAPI specs (`HubSpot-public-api-spec-collection`, one per API), in both the v3 and the date-versioned `2026-09` forms where both exist. Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Permanently deleting a contact needs approval](#gdpr-deletes-need-approval) | Require approval | A GDPR delete removes the contact and everything associated with it for good. If it is done by email and the address isn't found, the address is also blocked from future use. | Project recommendation |
| [Archiving a CRM record needs approval](#archiving-records-needs-approval) | Require approval | The record disappears from the CRM and from every list, report and workflow that uses it until someone restores it, which is possible for 90 days. | Project recommendation |
| [Archiving records in a batch needs approval](#batch-archives-need-approval) | Require approval | One call archives many records at once. | Project recommendation |
| [Merging records needs approval](#merging-records-needs-approval) | Require approval | Two records become one, and the API has no call to split them again. | Project recommendation |
| [Batch updates are logged](#batch-updates-are-logged) | Log | One call changes many records. Syncs do this routinely, so it is recorded rather than held. | Project recommendation |
| [Imports need approval](#imports-need-approval) | Require approval | An import creates or overwrites records from a file, often thousands at a time. | Project recommendation |
| [Exports need approval](#exports-need-approval) | Require approval | An export copies records, with the personal data in them, out of HubSpot into a file. | Project recommendation |
| [Subscribing a contact to email needs approval](#subscribing-contacts-needs-approval) | Require approval | Subscribing someone who hasn't agreed to it means sending them email they never asked for. | Project recommendation |
| [Sending marketing email needs approval](#sending-marketing-email-needs-approval) | Require approval | A marketing email goes to every contact on its lists at once. | Project recommendation |
| [Transactional email is logged](#transactional-email-is-logged) | Log | Each call emails one person in the company's name. It is how receipts and notices go out, so it is recorded rather than held. | Project recommendation |
| [Creating SMTP tokens or resetting their passwords is denied](#smtp-tokens-are-denied) | Deny | The response contains a password that lets anyone send email as the account. A person creates these in HubSpot. | Project recommendation |
| [Deleting properties or pipelines needs approval](#property-and-pipeline-deletes-need-approval) | Require approval | A property holds a value on every record of its type, and a pipeline holds every deal or ticket in its stages. Removing either affects all of them. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Access

- **Give the agent its own app with only the scopes it needs**, such as `crm.objects.contacts.read` without `.write` if it only reads, so its access can be revoked without breaking other integrations. *(Project recommendation)*
- **Use OAuth for an app installed in several accounts, and a static token or a service key for one account.** HubSpot: "all apps must use HubSpot's OAuth protocol directly, or use your app's static auth token if you're building an app installed in a single account." Service keys are configured with specific scopes and can be rotated. *(Provider requirement, [API usage guidelines](https://developers.hubspot.com/docs/developer-tooling/platform/usage-guidelines); [authentication](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/overview))*
- **Keep tokens out of the agent's prompt and logs.** HubSpot deactivates tokens it finds exposed on GitHub. *(Project recommendation)*

### Versions

HubSpot has moved to date-based API versions such as `2026-09`, and v1 to v3 APIs go unsupported from September 2027. These policies cover both the v3 and `2026-09` paths of the calls they name. *([Changelog](https://developers.hubspot.com/changelog/legacy-apis-and-legacy-apps-whats-going-unsupported-and-when))*

### Rate limits

HubSpot limits requests per app every 10 seconds and per account per day, and answers `429` when they are passed. Keep errors under 5% of a day's requests, which Marketplace apps must do. *(Provider requirement for Marketplace apps, [usage guidelines](https://developers.hubspot.com/docs/developer-tooling/platform/usage-guidelines))*

### Webhooks

Check the `X-HubSpot-Signature-v3` header with your app's client secret, compare it in constant time, and reject requests whose `X-HubSpot-Request-Timestamp` is more than 5 minutes old. *(Provider recommendation, [request validation](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/request-validation))*

### Consent

HubSpot tracks each contact's subscription preferences. An agent must not email contacts against them. Laws such as GDPR and CAN-SPAM apply to the sender.

## What these policies don't cover

- Creating and updating single records. They are an agent's everyday work.
- Workflows and sequences, which are in specs not pinned here.
- Unsubscribing a contact, which only reduces the email they get.

## Policies in detail

### `gdpr-deletes-need-approval`

**Require approval.** Permanently deleting a contact needs approval.

- **Calls:** `POST /crm/v3/objects/contacts/gdpr-delete`, `POST /crm/objects/2026-09/{objectType}/gdpr-delete`
- **Why:** A GDPR delete removes the contact and everything associated with it for good. If it is done by email and the address isn't found, the address is also blocked from future use.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Contacts API: GDPR delete](https://developers.hubspot.com/docs/api-reference/latest/crm/objects/contacts): Permanently delete a contact and all associated content to follow GDPR. If the email isn't found, the address is blocked from future use.
- **Note:** A GDPR request is a legal duty, so this is held for a person to confirm rather than denied.

### `archiving-records-needs-approval`

**Require approval.** Archiving a CRM record needs approval.

- **Calls:** `DELETE /crm/v3/objects/{objectType}/{objectId}`, `DELETE /crm/objects/2026-09/{objectType}/{objectId}`
- **Why:** The record disappears from the CRM and from every list, report and workflow that uses it until someone restores it, which is possible for 90 days.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Contacts API: archive](https://developers.hubspot.com/docs/api-reference/latest/crm/objects/contacts): Deleted contacts can be restored within 90 days of deletion.

### `batch-archives-need-approval`

**Require approval.** Archiving records in a batch needs approval.

- **Calls:** `POST /crm/v3/objects/{objectType}/batch/archive`, `POST /crm/objects/2026-09/{objectType}/batch/archive`
- **Why:** One call archives many records at once.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Contacts API: batch archive](https://developers.hubspot.com/docs/api-reference/latest/crm/objects/contacts): Archived contacts can be restored within 90 days of deletion.

### `merging-records-needs-approval`

**Require approval.** Merging records needs approval.

- **Calls:** `POST /crm/v3/objects/contacts/merge`, `POST /crm/objects/2026-09/{objectType}/merge`
- **Why:** Two records become one, and the API has no call to split them again.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.
- **Note:** The pinned v3 specs have a merge call for contacts only. Merges of other v3 object types, such as `POST /crm/v3/objects/companies/merge`, aren't covered; the `2026-09` path covers every object type.

### `batch-updates-are-logged`

**Log.** Batch updates are logged.

- **Calls:** `POST /crm/v3/objects/{objectType}/batch/update`, `POST /crm/v3/objects/{objectType}/batch/upsert`, `POST /crm/objects/2026-09/{objectType}/batch/update`, `POST /crm/objects/2026-09/{objectType}/batch/upsert`
- **Why:** One call changes many records. Syncs do this routinely, so it is recorded rather than held.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `imports-need-approval`

**Require approval.** Imports need approval.

- **Calls:** `POST /crm/v3/imports`
- **Why:** An import creates or overwrites records from a file, often thousands at a time.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `exports-need-approval`

**Require approval.** Exports need approval.

- **Calls:** `POST /crm/v3/exports/export/async`
- **Why:** An export copies records, with the personal data in them, out of HubSpot into a file.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `subscribing-contacts-needs-approval`

**Require approval.** Subscribing a contact to email needs approval.

- **Calls:** `POST /communication-preferences/v3/subscribe`
- **Why:** Subscribing someone who hasn't agreed to it means sending them email they never asked for.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Acceptable Use Policy](https://legal.hubspot.com/acceptable-use): "You may not use HubSpot to send spam."

### `sending-marketing-email-needs-approval`

**Require approval.** Sending marketing email needs approval.

- **Calls:** `POST /marketing/v3/emails/{emailId}/publish`, `POST /marketing/v4/email/single-send`
- **Why:** A marketing email goes to every contact on its lists at once.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Acceptable Use Policy](https://legal.hubspot.com/acceptable-use): "You may not use HubSpot to send spam."

### `transactional-email-is-logged`

**Log.** Transactional email is logged.

- **Calls:** `POST /marketing/v3/transactional/single-email/send`
- **Why:** Each call emails one person in the company's name. It is how receipts and notices go out, so it is recorded rather than held.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `smtp-tokens-are-denied`

**Deny.** Creating SMTP tokens or resetting their passwords is denied.

- **Calls:** `POST /marketing/v3/transactional/smtp-tokens`, `POST /marketing/v3/transactional/smtp-tokens/{tokenId}/password-reset`
- **Why:** The response contains a password that lets anyone send email as the account. A person creates these in HubSpot.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `property-and-pipeline-deletes-need-approval`

**Require approval.** Deleting properties or pipelines needs approval.

- **Calls:** `DELETE /crm/v3/properties/{objectType}/{propertyName}`, `POST /crm/v3/properties/{objectType}/batch/archive`, `DELETE /crm/v3/pipelines/{objectType}/{pipelineId}`
- **Why:** A property holds a value on every record of its type, and a pipeline holds every deal or ticket in its stages. Removing either affects all of them.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** none. No provider page states this directly; it follows from what the call does.

## Official sources

- [API usage guidelines and limits](https://developers.hubspot.com/docs/developer-tooling/platform/usage-guidelines)
- [Authentication overview](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/overview)
- [Validating requests](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/request-validation)
- [Contacts API](https://developers.hubspot.com/docs/api-reference/latest/crm/objects/contacts)
- [Acceptable Use Policy](https://legal.hubspot.com/acceptable-use)
- [Developer terms](https://legal.hubspot.com/developer-terms)
- [Legacy APIs and apps: what's going unsupported and when](https://developers.hubspot.com/changelog/legacy-apis-and-legacy-apps-whats-going-unsupported-and-when)
- [HubSpot public API spec collection](https://github.com/HubSpot/HubSpot-public-api-spec-collection)

Reviewed 2026-12-10.
