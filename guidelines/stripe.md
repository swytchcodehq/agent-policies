# Stripe

The policies in [policies/stripe.yaml](../policies/stripe.yaml) hold money movement, payout destinations, irreversible billing changes and credential access for a person's approval. This page covers what Stripe recommends that a per-call policy can't enforce. Set these up alongside the policies.

## Policies

[policies/stripe.yaml](../policies/stripe.yaml) has 16 policies. "Swytchcode default" means Stripe doesn't ask for this rule itself: we chose it, and the link shows what in Stripe's docs it rests on.

- **`refunds-need-approval`** (needs approval). Refunds need a person's approval. Swytchcode default. [Refund and cancel payments](https://docs.stripe.com/refunds): Some card refunds can be cancelled for a short time, and only in the Dashboard. Other refunds can be cancelled only while Stripe is still collecting the customer's bank details.
- **`large-payments-need-approval`** (needs approval). Payments over 1,000 USD, EUR or GBP need approval. Swytchcode default. [Create a PaymentIntent](https://docs.stripe.com/api/payment_intents/create): amount is a positive integer in the smallest currency unit, for example 100 cents to charge $1.00. The 1,000 threshold is a starting point. Lower it, or add currencies, to match the business.
- **`payouts-daily-total`** (needs approval). Payouts over 10,000 USD, EUR or GBP in a day need approval. Swytchcode default. [Create a payout](https://docs.stripe.com/api/payouts/create): A payout sends funds to your own bank account, and the Stripe balance must cover it. The 10,000 a day threshold is a starting point.
- **`transfers-need-approval`** (needs approval). Transfers to other accounts need approval. Swytchcode default. [Create a transfer](https://docs.stripe.com/api/transfers/create): A transfer sends funds from your Stripe account to a connected account.
- **`payout-destination-changes-need-approval`** (needs approval). Changing a connected account's bank account or card needs approval. Swytchcode default. [Create a bank account](https://docs.stripe.com/api/external_account_bank_accounts/create): A new bank account becomes the default for its currency if the owner has no other external account in that currency, or if default_for_currency is true.
- **`no-customer-deletion`** (blocked). Agents can't delete customers. Swytchcode default. [Delete a customer](https://docs.stripe.com/api/customers/delete): Permanently deletes a customer. It cannot be undone. Also immediately cancels any active subscriptions on the customer.
- **`no-connected-account-deletion`** (blocked). Agents can't delete connected accounts. Swytchcode default. [Delete an account](https://docs.stripe.com/api/accounts/delete): Platforms can delete accounts they manage. Live-mode accounts can be deleted once all balances are zero, except accounts where Stripe is responsible for negative balances.
- **`closing-disputes-needs-approval`** (needs approval). Closing a dispute needs approval. Swytchcode default. [Close a dispute](https://docs.stripe.com/api/disputes/close): Closing a dispute accepts it as lost and changes its status from needs_response to lost. Closing a dispute is irreversible.
- **`subscription-cancellation-needs-approval`** (needs approval). Cancelling a subscription needs approval. Swytchcode default. [Cancel a subscription](https://docs.stripe.com/api/subscriptions/cancel): Cancels a subscription immediately. The customer won't be charged again. After it is cancelled, the subscription is largely immutable; only its metadata and cancellation_details can change.
- **`invoice-void-and-credit-needs-approval`** (needs approval). Voiding invoices and issuing credit notes need approval. Swytchcode default. [Void an invoice](https://docs.stripe.com/api/invoices/void): Marks a finalized invoice as void. This cannot be undone. [Create a credit note](https://docs.stripe.com/api/credit_notes/create): A credit note can refund the customer, credit their balance, or reduce what they owe.
- **`paying-invoices-needs-approval`** (needs approval). Paying an invoice outside its schedule needs approval. Swytchcode default. [Pay an invoice](https://docs.stripe.com/api/invoices/pay): Attempts payment on an invoice out of the normal collection schedule.
- **`webhook-endpoint-changes-need-approval`** (needs approval). Adding, changing or removing webhook endpoints needs approval. Swytchcode default. [Stripe best-practices agent skill](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/SKILL.md): Webhooks are recommended for every payment integration and required for subscriptions and asynchronous payment methods. Fulfilment belongs in a webhook handler. [Stripe best-practices skill, security reference](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/references/security.md): Verify every webhook's signature. Webhook signing secrets need the same care as secret API keys.
- **`issuing-cards-need-approval`** (needs approval). Creating Issuing cards needs approval. Swytchcode default. [Create a card](https://docs.stripe.com/api/issuing/cards/create): Creates an Issuing Card object.
- **`dashboard-login-links-need-approval`** (needs approval). Creating login links for connected accounts needs approval. Swytchcode default. [Create a login link](https://docs.stripe.com/api/accounts/login_link/create): Creates a login link for a connected account to access the Express Dashboard.
- **`no-reading-app-secrets`** (blocked). Agents can't read secrets from the Stripe Apps secret store. Swytchcode default. [Stripe best-practices skill, security reference](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/references/security.md): Never share secret keys with third parties. Code must never log keys or include them in error messages or analytics.
- **`app-secret-changes-need-approval`** (needs approval). Setting or deleting Stripe Apps secrets needs approval. Swytchcode default. [Secret Store API](https://docs.stripe.com/stripe-apps/store-secrets): Use the Secret Store API to persist sensitive data, such as authentication credentials.

## Keys

- **Give the agent a restricted API key (`rk_`), not a secret key (`sk_`).** Stripe recommends restricted keys for most uses and no longer recommends secret keys for new ones. Stripe also lets you tag a restricted key as belonging to an autonomous agent. Grant only the permissions the agent needs. A policy can't stop a call the key allows but no policy covers; the key's permissions can. *(Stripe recommendation)*
- **Use a separate key for each environment and each service**, so one leaked key exposes only that part. *(Stripe recommendation)*
- **Keep keys out of code, logs, error messages and the agent's context.** Store them in a secrets vault. If a key leaks, roll it at once and check its request logs. *(Stripe recommendation)*
- **Set access policies (IP restrictions) on each key.** *(Stripe recommendation)*

## Test and live mode

Which mode a call runs in depends on the key, not the call, so these policies apply the same way in both. Build and test the agent with sandbox keys (`sk_test_`, `rk_test_`), and give it a live key only when you're ready.

## Retries and idempotency

Send an `Idempotency-Key` header with every create or update the agent retries, so a retry after a network error can't create a second payment or refund. Stripe keeps the first response for a key and returns it on retries. Don't put personal data in the key. Policies match the method, path and body, so they can't check for this header. *(Stripe recommendation)*

## Webhooks

Verify the signature of every webhook before acting on it, and treat the signing secret like an API key. Fulfil orders from webhook events, not from the agent's own reading of a payment's status. *(Stripe recommendation)*

## Thresholds

`large-payments-need-approval` and `payouts-daily-total` use 1,000 and 10,000 in USD, EUR and GBP, in cents. They're starting points: change the amounts, or add a policy for each other currency you use. Zero-decimal currencies such as JPY use whole units, so they need their own threshold.

## What these policies don't cover

- Creating and updating customers, products, prices, payment links and Checkout Sessions. These usually don't move money on their own.
- Accounts v2 (`/v2/...`) endpoints, which aren't in the v1 spec the file is checked against.
- Calls the key itself forbids. A restricted key is the first limit; these policies come after it.

## Sources

- [API keys](https://docs.stripe.com/keys)
- [Stripe best-practices agent skill](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/SKILL.md) and its [security reference](https://github.com/stripe/ai/blob/main/skills/stripe-best-practices/references/security.md)
- [Idempotent requests](https://docs.stripe.com/api/idempotent_requests)
- [Webhooks](https://docs.stripe.com/webhooks)
- [Go-live checklist](https://docs.stripe.com/get-started/checklist/go-live)
- [Connect](https://docs.stripe.com/connect)

Reviewed 2026-12-09.
