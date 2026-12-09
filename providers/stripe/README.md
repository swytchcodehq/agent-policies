# Stripe

Recommended safety policies for AI agents using the Stripe API. They are conservative starting points: review them and change what doesn't fit your application.

**Machine-readable rules:** [policies.yaml](policies.yaml), 16 policies, checked against Stripe's OpenAPI spec (`stripe-openapi 2026-09-30.endive`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Refunds need a person's approval](#refunds-need-approval) | Require approval | Money goes back to the customer. Most refunds can't be cancelled through the API once they are made. | Project recommendation |
| [Payments over 1,000 USD, EUR or GBP need approval](#large-payments-need-approval) | Require approval | Limits what a looping or misled agent can charge a customer in one call. Amounts are in cents, so 100000 is 1,000.00. | Project recommendation |
| [Payouts over 10,000 USD, EUR or GBP in a day need approval](#payouts-daily-total) | Require approval | Many small payouts to the bank add up to the same loss as one large one. Each currency has its own total; amounts are in cents. | Project recommendation |
| [Transfers to other accounts need approval](#transfers-need-approval) | Require approval | Money leaves the Stripe balance for a connected account or an outside bank account, and the agent chooses where it goes. | Project recommendation |
| [Changing a connected account's bank account or card needs approval](#payout-destination-changes-need-approval) | Require approval | These are where payouts go. A new bank account can become the default for its currency, so the next payout could reach someone else. | Project recommendation |
| [Agents can't delete customers](#no-customer-deletion) | Deny | Deleting a customer can't be undone and immediately cancels their active subscriptions. | Project recommendation |
| [Agents can't delete connected accounts](#no-connected-account-deletion) | Deny | Deleting a connected account removes a business from the platform, along with its access to payouts and its Dashboard. | Project recommendation |
| [Closing a dispute needs approval](#closing-disputes-needs-approval) | Require approval | Closing a dispute accepts it as lost, and Stripe says closing is irreversible. | Project recommendation |
| [Cancelling a subscription needs approval](#subscription-cancellation-needs-approval) | Require approval | Cancellation is immediate, the customer isn't charged again, and a cancelled subscription can't be changed back. | Project recommendation |
| [Voiding invoices and issuing credit notes need approval](#invoice-void-and-credit-needs-approval) | Require approval | Voiding a finalized invoice can't be undone, and a credit note can refund money or credit the customer's balance. | Project recommendation |
| [Paying an invoice outside its schedule needs approval](#paying-invoices-needs-approval) | Require approval | Payment is taken at once, outside the invoice's normal collection schedule, without the customer taking part. | Project recommendation |
| [Adding, changing or removing webhook endpoints needs approval](#webhook-endpoint-changes-need-approval) | Require approval | A new endpoint receives events with customer and payment details at any URL, and removing one can stop fulfilment, which Stripe says belongs in webhook handlers. | Project recommendation |
| [Creating Issuing cards needs approval](#issuing-cards-need-approval) | Require approval | A new card can make purchases paid from the Issuing balance. | Project recommendation |
| [Creating login links for connected accounts needs approval](#dashboard-login-links-need-approval) | Require approval | A login link opens a connected account's Express Dashboard for whoever has the link. | Project recommendation |
| [Agents can't read secrets from the Stripe Apps secret store](#no-reading-app-secrets) | Deny | The secret store holds credentials for other services. An agent that reads one has it in its context, where a prompt injection can leak it. | Project recommendation |
| [Setting or deleting Stripe Apps secrets needs approval](#app-secret-changes-need-approval) | Require approval | Overwriting or deleting a stored credential can break the app that uses it or point it at another account. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Keys

- **Give the agent a restricted API key (`rk_`), not a secret key (`sk_`).** Stripe recommends restricted keys for most uses and no longer recommends secret keys for new ones. Stripe also lets you tag a restricted key as belonging to an autonomous agent. Grant only the permissions the agent needs. A policy can't stop a call the key allows but no policy covers; the key's permissions can. *(Stripe recommendation)*
- **Use a separate key for each environment and each service**, so one leaked key exposes only that part. *(Stripe recommendation)*
- **Keep keys out of code, logs, error messages and the agent's context.** Store them in a secrets vault. If a key leaks, roll it at once and check its request logs. *(Stripe recommendation)*
- **Set access policies (IP restrictions) on each key.** *(Stripe recommendation)*

### Test and live mode

Which mode a call runs in depends on the key, not the call, so these policies apply the same way in both. Build and test the agent with sandbox keys (`sk_test_`, `rk_test_`), and give it a live key only when you're ready.

### Retries and idempotency

Send an `Idempotency-Key` header with every create or update the agent retries, so a retry after a network error can't create a second payment or refund. Stripe keeps the first response for a key and returns it on retries. Don't put personal data in the key. Policies match the method, path and body, so they can't check for this header. *(Stripe recommendation)*

### Webhooks

Verify the signature of every webhook before acting on it, and treat the signing secret like an API key. Fulfil orders from webhook events, not from the agent's own reading of a payment's status. *(Stripe recommendation)*

## Thresholds

`large-payments-need-approval` and `payouts-daily-total` use 1,000 and 10,000 in USD, EUR and GBP, in cents. They're starting points: change the amounts, or add a policy for each other currency you use. Zero-decimal currencies such as JPY use whole units, so they need their own threshold.

## What these policies don't cover

- Creating and updating customers, products, prices, payment links and Checkout Sessions. These usually don't move money on their own.
- Accounts v2 (`/v2/...`) endpoints, which aren't in the v1 spec the file is checked against.
- Calls the key itself forbids. A restricted key is the first limit; these policies come after it.

## Policies in detail

### `refunds-need-approval`

**Require approval.** Refunds need a person's approval.

- **Calls:** `POST /v1/refunds`, `POST /v1/charges/{charge}/refunds`, `POST /v1/charges/{charge}/refund`, `POST /v1/application_fees/{id}/refunds`, `POST /v1/application_fees/{id}/refund`
- **Why:** Money goes back to the customer. Most refunds can't be cancelled through the API once they are made.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Refund and cancel payments](https://docs.stripe.com/refunds), section "Cancel a refund": Some card refunds can be cancelled for a short time, and only in the Dashboard. Other refunds can be cancelled only while Stripe is still collecting the customer's bank details.

### `large-payments-need-approval`

**Require approval.** Payments over 1,000 USD, EUR or GBP need approval.

- **Calls:** `POST /v1/payment_intents`, `POST /v1/charges`
- **When:** `currency` is one of usd, eur, gbp and `amount` > 100000
- **Why:** Limits what a looping or misled agent can charge a customer in one call. Amounts are in cents, so 100000 is 1,000.00.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a PaymentIntent](https://docs.stripe.com/api/payment_intents/create), section "amount": amount is a positive integer in the smallest currency unit, for example 100 cents to charge $1.00.
- **Note:** The 1,000 threshold is a starting point. Lower it, or add currencies, to match the business.

### `payouts-daily-total`

**Require approval.** Payouts over 10,000 USD, EUR or GBP in a day need approval.

- **Calls:** `POST /v1/payouts`
- **When:** `currency` is one of usd, eur, gbp
- **Limit:** acts once the total of `amount` over 24h, this call included, is more than 1000000
- **Why:** Many small payouts to the bank add up to the same loss as one large one. Each currency has its own total; amounts are in cents.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a payout](https://docs.stripe.com/api/payouts/create): A payout sends funds to your own bank account, and the Stripe balance must cover it.
- **Note:** The 10,000 a day threshold is a starting point.

### `transfers-need-approval`

**Require approval.** Transfers to other accounts need approval.

- **Calls:** `POST /v1/transfers`, `POST /v1/treasury/outbound_payments`, `POST /v1/treasury/outbound_transfers`
- **Why:** Money leaves the Stripe balance for a connected account or an outside bank account, and the agent chooses where it goes.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a transfer](https://docs.stripe.com/api/transfers/create): A transfer sends funds from your Stripe account to a connected account.

### `payout-destination-changes-need-approval`

**Require approval.** Changing a connected account's bank account or card needs approval.

- **Calls:** `POST /v1/accounts/{account}/external_accounts`, `POST /v1/accounts/{account}/external_accounts/{id}`, `DELETE /v1/accounts/{account}/external_accounts/{id}`, `POST /v1/accounts/{account}/bank_accounts`, `POST /v1/accounts/{account}/bank_accounts/{id}`, `DELETE /v1/accounts/{account}/bank_accounts/{id}`
- **Why:** These are where payouts go. A new bank account can become the default for its currency, so the next payout could reach someone else.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a bank account](https://docs.stripe.com/api/external_account_bank_accounts/create): A new bank account becomes the default for its currency if the owner has no other external account in that currency, or if default_for_currency is true.

### `no-customer-deletion`

**Deny.** Agents can't delete customers.

- **Calls:** `DELETE /v1/customers/{customer}`
- **Why:** Deleting a customer can't be undone and immediately cancels their active subscriptions.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Delete a customer](https://docs.stripe.com/api/customers/delete): Permanently deletes a customer. It cannot be undone. Also immediately cancels any active subscriptions on the customer.

### `no-connected-account-deletion`

**Deny.** Agents can't delete connected accounts.

- **Calls:** `DELETE /v1/accounts/{account}`
- **Why:** Deleting a connected account removes a business from the platform, along with its access to payouts and its Dashboard.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Delete an account](https://docs.stripe.com/api/accounts/delete): Platforms can delete accounts they manage. Live-mode accounts can be deleted once all balances are zero, except accounts where Stripe is responsible for negative balances.

### `closing-disputes-needs-approval`

**Require approval.** Closing a dispute needs approval.

- **Calls:** `POST /v1/disputes/{dispute}/close`, `POST /v1/charges/{charge}/dispute/close`
- **Why:** Closing a dispute accepts it as lost, and Stripe says closing is irreversible.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Close a dispute](https://docs.stripe.com/api/disputes/close): Closing a dispute accepts it as lost and changes its status from needs_response to lost. Closing a dispute is irreversible.

### `subscription-cancellation-needs-approval`

**Require approval.** Cancelling a subscription needs approval.

- **Calls:** `DELETE /v1/subscriptions/{subscription_exposed_id}`, `DELETE /v1/customers/{customer}/subscriptions/{subscription_exposed_id}`
- **Why:** Cancellation is immediate, the customer isn't charged again, and a cancelled subscription can't be changed back.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Cancel a subscription](https://docs.stripe.com/api/subscriptions/cancel): Cancels a subscription immediately. The customer won't be charged again. After it is cancelled, the subscription is largely immutable; only its metadata and cancellation_details can change.

### `invoice-void-and-credit-needs-approval`

**Require approval.** Voiding invoices and issuing credit notes need approval.

- **Calls:** `POST /v1/invoices/{invoice}/void`, `POST /v1/credit_notes`, `POST /v1/credit_notes/{id}/void`
- **Why:** Voiding a finalized invoice can't be undone, and a credit note can refund money or credit the customer's balance.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Void an invoice](https://docs.stripe.com/api/invoices/void): Marks a finalized invoice as void. This cannot be undone.
- **Source:** [Create a credit note](https://docs.stripe.com/api/credit_notes/create): A credit note can refund the customer, credit their balance, or reduce what they owe.

### `paying-invoices-needs-approval`

**Require approval.** Paying an invoice outside its schedule needs approval.

- **Calls:** `POST /v1/invoices/{invoice}/pay`
- **Why:** Payment is taken at once, outside the invoice's normal collection schedule, without the customer taking part.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Pay an invoice](https://docs.stripe.com/api/invoices/pay): Attempts payment on an invoice out of the normal collection schedule.

### `webhook-endpoint-changes-need-approval`

**Require approval.** Adding, changing or removing webhook endpoints needs approval.

- **Calls:** `POST /v1/webhook_endpoints`, `POST /v1/webhook_endpoints/{webhook_endpoint}`, `DELETE /v1/webhook_endpoints/{webhook_endpoint}`
- **Why:** A new endpoint receives events with customer and payment details at any URL, and removing one can stop fulfilment, which Stripe says belongs in webhook handlers.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Stripe best-practices agent skill](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/SKILL.md), section "Critical rules": Webhooks are recommended for every payment integration and required for subscriptions and asynchronous payment methods. Fulfilment belongs in a webhook handler.
- **Source:** [Stripe best-practices skill, security reference](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/references/security.md), section "Webhook security": Verify every webhook's signature. Webhook signing secrets need the same care as secret API keys.

### `issuing-cards-need-approval`

**Require approval.** Creating Issuing cards needs approval.

- **Calls:** `POST /v1/issuing/cards`
- **Why:** A new card can make purchases paid from the Issuing balance.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a card](https://docs.stripe.com/api/issuing/cards/create): Creates an Issuing Card object.

### `dashboard-login-links-need-approval`

**Require approval.** Creating login links for connected accounts needs approval.

- **Calls:** `POST /v1/accounts/{account}/login_links`
- **Why:** A login link opens a connected account's Express Dashboard for whoever has the link.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Create a login link](https://docs.stripe.com/api/accounts/login_link/create): Creates a login link for a connected account to access the Express Dashboard.

### `no-reading-app-secrets`

**Deny.** Agents can't read secrets from the Stripe Apps secret store.

- **Calls:** `GET /v1/apps/secrets/find`, `GET /v1/apps/secrets`
- **Why:** The secret store holds credentials for other services. An agent that reads one has it in its context, where a prompt injection can leak it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Stripe best-practices skill, security reference](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/references/security.md), section "API keys": Never share secret keys with third parties. Code must never log keys or include them in error messages or analytics.

### `app-secret-changes-need-approval`

**Require approval.** Setting or deleting Stripe Apps secrets needs approval.

- **Calls:** `POST /v1/apps/secrets`, `POST /v1/apps/secrets/delete`
- **Why:** Overwriting or deleting a stored credential can break the app that uses it or point it at another account.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Secret Store API](https://docs.stripe.com/stripe-apps/store-secrets): Use the Secret Store API to persist sensitive data, such as authentication credentials.

## Official sources

- [API keys](https://docs.stripe.com/keys)
- [Stripe best-practices agent skill](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/SKILL.md) and its [security reference](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/references/security.md)
- [Idempotent requests](https://docs.stripe.com/api/idempotent_requests)
- [Webhooks](https://docs.stripe.com/webhooks)
- [Go-live checklist](https://docs.stripe.com/get-started/checklist/go-live)
- [Connect](https://docs.stripe.com/connect)

Reviewed 2026-12-09.
