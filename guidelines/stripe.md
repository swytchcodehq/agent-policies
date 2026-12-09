# Stripe

The policies in [providers/stripe.yaml](../providers/stripe.yaml) hold money movement, payout destinations, irreversible billing changes and credential access for a person's approval. This page covers what Stripe recommends that a per-call policy can't enforce. Set these up alongside the policies.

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
