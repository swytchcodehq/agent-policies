# PayPal

Recommended safety policies for AI agents using PayPal's REST APIs: payments, payouts, checkout orders, disputes, subscriptions, invoicing and webhooks. They are conservative starting points: review them and change what doesn't fit your application.

**Machine-readable rules:** [policies.yaml](policies.yaml), 11 policies, checked against PayPal's official OpenAPI specs (`paypal-rest-api-specifications`, one per API). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Refunds need a person's approval](#refunds-need-approval) | Require approval | Money goes back to the buyer and leaves the merchant's balance. | Project recommendation |
| [Payouts need a person's approval](#payouts-need-approval) | Require approval | A payout sends money to other people's PayPal accounts, and only items nobody has claimed yet can be cancelled. | Project recommendation |
| [Voiding an authorized payment needs approval](#voiding-authorizations-needs-approval) | Require approval | A void cancels the hold on the buyer's funds, so the merchant can no longer capture that payment. | Project recommendation |
| [Capturing payments is logged](#captures-are-logged) | Log | A capture takes the buyer's money. It is the normal end of a sale, so it is recorded rather than held. | Project recommendation |
| [Settling a dispute needs approval](#settling-disputes-needs-approval) | Require approval | Accepting a claim or making or accepting an offer commits the merchant to paying the buyer. | Project recommendation |
| [Answering a dispute needs approval](#dispute-responses-need-approval) | Require approval | Evidence, appeals and messages become part of the case PayPal decides on, and can't be taken back once sent. | Project recommendation |
| [Cancelling a subscription needs approval](#cancelling-subscriptions-needs-approval) | Require approval | The subscriber stops being billed and loses what they pay for. PayPal's API has no call to undo a cancellation. | Project recommendation |
| [Suspending or revising a subscription needs approval](#subscription-changes-need-approval) | Require approval | Suspending stops service the subscriber pays for; revising changes their plan or quantity, and so what they are charged. | Project recommendation |
| [Changing a plan's prices needs approval](#plan-pricing-changes-need-approval) | Require approval | A new price applies to every subscriber on the plan, not just one customer. | Project recommendation |
| [Sending invoices and reminders needs approval](#sending-invoices-needs-approval) | Require approval | An invoice emails a customer asking them to pay, in the merchant's name. | Project recommendation |
| [Creating, changing or deleting webhooks needs approval](#webhook-changes-need-approval) | Require approval | A webhook sends payment events, with buyer details, to whatever URL it names. Deleting one silently stops the merchant's own systems hearing about payments. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Credentials

- **Keep the client ID and secret out of the agent's prompt and logs.** Whoever has them can get an access token and act for the account. *(Project recommendation)*
- **Cache access tokens instead of getting a new one for each call.** PayPal: "Rather than generate an OAuth 2.0 access token for each transaction, cache tokens." *(Provider recommendation, [rate limiting](https://developer.paypal.com/api/rest/reference/rate-limiting/))*
- **Test with sandbox credentials** at `https://api-m.sandbox.paypal.com`. Two dispute calls, `adjudicate` and `require-evidence`, work only there.

### Retries and idempotency

- **Send `PayPal-Request-Id` on POST calls that move money**, so a retry after a timeout doesn't refund or pay twice. PayPal: "Use this header to enforce idempotency on REST API POST calls." Support varies by API, so check each call's reference. *(Provider recommendation, [API requests](https://developer.paypal.com/api/rest/requests/))*
- **PayPal doesn't publish rate limits.** It may answer `429` when traffic looks abusive. It says: "Do not poll and instead use webhooks or IPN." *(Provider recommendation, [rate limiting](https://developer.paypal.com/api/rest/reference/rate-limiting/))*

### Webhooks

- **Verify every event before acting on it.** PayPal prefers checking the signature yourself, against `paypal-transmission-sig` and the certificate at `paypal-cert-url`, over posting it back to `/v1/notifications/verify-webhook-signature`. *(Provider recommendation, [webhooks](https://developer.paypal.com/api/rest/webhooks/rest/))*
- **Listen on HTTPS, port 443.** *(Provider requirement, [webhooks](https://developer.paypal.com/api/rest/webhooks/rest/))*
- **Expect repeats.** PayPal retries a delivery up to 25 times over 3 days until it gets a 2xx, so skip events whose ID you have already handled. *(Project recommendation)*

## What these policies don't cover

- Amounts. Every refund and payout is held, whatever its size. PayPal sends amounts as text in each currency's major unit (`"10.99"`), and a payout can have many items, so there is no single field to set a threshold on.
- Creating orders and authorizing payments. The buyer approves those in PayPal.
- Cancelling an unclaimed payout item, which can only reduce what is paid.

## Policies in detail

### `refunds-need-approval`

**Require approval.** Refunds need a person's approval.

- **Calls:** `POST /v2/payments/captures/{capture_id}/refund`
- **Why:** Money goes back to the buyer and leaves the merchant's balance.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Refund captured payment](https://developer.paypal.com/docs/api/payments/v2/): Refunds a captured payment, by ID.

### `payouts-need-approval`

**Require approval.** Payouts need a person's approval.

- **Calls:** `POST /v1/payments/payouts`
- **Why:** A payout sends money to other people's PayPal accounts, and only items nobody has claimed yet can be cancelled.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Payouts API](https://developer.paypal.com/docs/api/payments.payouts-batch/v1/): The only way back is to cancel an unclaimed payout item, by ID. Once the recipient claims it, the money is theirs.

### `voiding-authorizations-needs-approval`

**Require approval.** Voiding an authorized payment needs approval.

- **Calls:** `POST /v2/payments/authorizations/{authorization_id}/void`
- **Why:** A void cancels the hold on the buyer's funds, so the merchant can no longer capture that payment.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Void authorized payment](https://developer.paypal.com/docs/api/payments/v2/): Voids, or cancels, an authorized payment, by ID.

### `captures-are-logged`

**Log.** Capturing payments is logged.

- **Calls:** `POST /v2/payments/authorizations/{authorization_id}/capture`, `POST /v2/checkout/orders/{id}/capture`, `POST /v1/billing/subscriptions/{id}/capture`
- **Why:** A capture takes the buyer's money. It is the normal end of a sale, so it is recorded rather than held.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Capture authorized payment](https://developer.paypal.com/docs/api/payments/v2/): Captures an authorized payment, by ID.
- **Note:** Add a `require_approval` policy in your project if your agent shouldn't take payments on its own.

### `settling-disputes-needs-approval`

**Require approval.** Settling a dispute needs approval.

- **Calls:** `POST /v1/customer/disputes/{id}/accept-claim`, `POST /v1/customer/disputes/{id}/make-offer`, `POST /v1/customer/disputes/{id}/accept-offer`
- **Why:** Accepting a claim or making or accepting an offer commits the merchant to paying the buyer.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Disputes API](https://developer.paypal.com/docs/api/customer-disputes/v1/): Accept claim accepts liability for a claim. If the customer accepts an offer the merchant makes, PayPal automatically makes a refund.

### `dispute-responses-need-approval`

**Require approval.** Answering a dispute needs approval.

- **Calls:** `POST /v1/customer/disputes/{id}/provide-evidence`, `POST /v1/customer/disputes/{id}/provide-supporting-info`, `POST /v1/customer/disputes/{id}/appeal`, `POST /v1/customer/disputes/{id}/send-message`, `POST /v1/customer/disputes/{id}/acknowledge-return-item`
- **Why:** Evidence, appeals and messages become part of the case PayPal decides on, and can't be taken back once sent.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Disputes API](https://developer.paypal.com/docs/api/customer-disputes/v1/): Send message sends a message about a dispute to the other party in it. Evidence and appeals go to PayPal as part of the case.

### `cancelling-subscriptions-needs-approval`

**Require approval.** Cancelling a subscription needs approval.

- **Calls:** `POST /v1/billing/subscriptions/{id}/cancel`
- **Why:** The subscriber stops being billed and loses what they pay for. PayPal's API has no call to undo a cancellation.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Cancel subscription](https://developer.paypal.com/docs/api/subscriptions/v1/): Cancels the subscription. The reference lists no call to reactivate a cancelled one.

### `subscription-changes-need-approval`

**Require approval.** Suspending or revising a subscription needs approval.

- **Calls:** `POST /v1/billing/subscriptions/{id}/suspend`, `POST /v1/billing/subscriptions/{id}/revise`
- **Why:** Suspending stops service the subscriber pays for; revising changes their plan or quantity, and so what they are charged.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Subscriptions API](https://developer.paypal.com/docs/api/subscriptions/v1/): Revise updates the quantity of the product or service, or switches the plan. PayPal notes this type of update requires the buyer's consent.

### `plan-pricing-changes-need-approval`

**Require approval.** Changing a plan's prices needs approval.

- **Calls:** `POST /v1/billing/plans/{id}/update-pricing-schemes`
- **Why:** A new price applies to every subscriber on the plan, not just one customer.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Update pricing](https://developer.paypal.com/docs/api/subscriptions/v1/): Updates pricing for a plan, for example a regular billing cycle from $5 per month to $7 per month.

### `sending-invoices-needs-approval`

**Require approval.** Sending invoices and reminders needs approval.

- **Calls:** `POST /v2/invoicing/invoices/{invoice_id}/send`, `POST /v2/invoicing/invoices/{invoice_id}/remind`
- **Why:** An invoice emails a customer asking them to pay, in the merchant's name.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Invoicing API](https://developer.paypal.com/docs/api/invoicing/v2/): Send invoice sends the invoice to the customer, or schedules it for its issue date. Remind sends the payer a reminder.

### `webhook-changes-need-approval`

**Require approval.** Creating, changing or deleting webhooks needs approval.

- **Calls:** `POST /v1/notifications/webhooks`, `PATCH /v1/notifications/webhooks/{webhook_id}`, `DELETE /v1/notifications/webhooks/{webhook_id}`
- **Why:** A webhook sends payment events, with buyer details, to whatever URL it names. Deleting one silently stops the merchant's own systems hearing about payments.
- **Basis:** Project recommendation. Last checked 2026-12-10.
- **Source:** [Webhooks](https://developer.paypal.com/api/rest/webhooks/rest/): A webhook delivers events to the listener URL it names.

## Official sources

- [REST API overview](https://developer.paypal.com/api/rest/)
- [API requests and PayPal-Request-Id](https://developer.paypal.com/api/rest/requests/)
- [Rate limiting](https://developer.paypal.com/api/rest/reference/rate-limiting/)
- [Webhooks](https://developer.paypal.com/api/rest/webhooks/rest/)
- [Payments API](https://developer.paypal.com/docs/api/payments/v2/)
- [Payouts API](https://developer.paypal.com/docs/api/payments.payouts-batch/v1/)
- [Disputes API](https://developer.paypal.com/docs/api/customer-disputes/v1/)
- [Subscriptions API](https://developer.paypal.com/docs/api/subscriptions/v1/)
- [PayPal REST API specifications](https://github.com/paypal/paypal-rest-api-specifications)

Reviewed 2026-12-10.
