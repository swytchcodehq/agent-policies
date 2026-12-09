# Policy format, version 1

This folder holds one file per provider, such as [stripe.yaml](stripe.yaml). A file lists the API calls an AI agent should not make on its own, and what should happen instead. The format uses only what the provider's public API defines: HTTP method, path and request body field names. Any tool can read it; nothing in it is specific to one product.

| File | What it is |
|---|---|
| `<provider>.yaml` | One provider's policies, in the format below. |
| [schema.json](schema.json) | The same rules as a JSON Schema, for editors and validators. |
| [specs.yaml](specs.yaml) | The provider's OpenAPI spec that CI checks each file against, pinned by URL and sha256. Only maintainers change it. |

## A file

```yaml
format: 1
provider: stripe
api_base: https://api.stripe.com
spec: stripe-openapi 2026-02-25.clover
policies:
  - id: refunds-need-approval
    title: Refunds need a person's approval
    why: Money leaves the account and a refund can't be reversed.
    risk: high
    match:
      - method: POST
        path: /v1/refunds
    action: require_approval
    examples:
      - call: POST /v1/refunds
        body: { charge: ch_123 }
        expect: require_approval
      - call: GET /v1/refunds
        expect: allowed
```

| Key | Required | Meaning |
|---|---|---|
| `format` | yes | Always `1`. A reader that doesn't know a format must refuse the file rather than guess. |
| `provider` | yes | Lowercase provider name, matching the file name (`stripe` for `stripe.yaml`). |
| `api_base` | yes | The API's https base URL, as in the provider's docs. Its path (`/v0` in `https://api.bridge.xyz/v0`) comes before every policy path. |
| `spec` | yes | Name and version of the API spec the paths and fields were checked against. |
| `policies` | yes | The policies, at least one. |

Unknown keys are errors anywhere in the file, so a misspelt key is never silently ignored.

## A policy

| Key | Required | Meaning |
|---|---|---|
| `id` | yes | Lowercase words joined by hyphens, unique in the file. Never reuse the id of a removed policy for a different rule. |
| `title` | yes | One line saying what the policy does. |
| `why` | yes | What goes wrong without it. Shown to whoever is stopped by it. |
| `risk` | yes | `low`, `medium`, `high` or `critical`. |
| `match` | yes | The calls the policy covers: a list of `method` and `path`. A call matching any entry is covered. |
| `when` | no | Conditions on the request body; all must hold. |
| `limit` | no | Act only once a total over a time window is passed. |
| `action` | yes | `deny`, `require_approval` or `log`. |
| `examples` | yes | Calls and what the policy should do to each. |

### match

- `method` is `GET`, `POST`, `PUT`, `PATCH` or `DELETE`.
- `path` is copied exactly from the spec, with `{param}` placeholders: `/v1/customers/{customer}`. It starts with `/` and has no query string, wildcard or empty segment.
- A placeholder matches one path segment. `/v1/customers/{customer}` matches `/v1/customers/cus_123` but not `/v1/customers/cus_123/discount`.
- A trailing slash on the call is ignored.
- A path must name an endpoint. `/` and paths made only of placeholders (`/{id}`) are refused.

### when

```yaml
when:
  - field: currency
    op: in
    value: [usd, eur, gbp]
  - field: amount
    op: gt
    value: 10000
```

- `field` is a request body field as named in the provider's docs. Use dots for nested fields (`source.currency`) and `[*]` for every item of a list (`items[*].price`).
- `op` is `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `in` or `not_in`.
- `value` is a number, text or true/false, or a list for `in` and `not_in`.
- Text is compared without regard to case: `usd` also matches `USD`.
- Numbers sent as text (`"150.00"`) are compared as numbers.
- A policy that compares an amount should also name the currency (`currency eq usd`). The same number is a different sum in each currency, and amounts are often in the currency's smallest unit (cents).

### limit

```yaml
limit:
  sum: amount    # leave out to count calls instead
  max: 10000
  window: 24h
```

- The policy acts when the total over the last `window`, this call included, is more than `max`.
- With `sum`, the total adds up that body field; without it, the total counts calls.
- `window` is a number followed by `s`, `m`, `h` or `d`: `10m`, `24h`, `7d`.
- **Which calls count.** A total only counts calls to the policy's own method and path. Calls also have to share the values of the policy's `eq` and `in` fields, compared without case. So with `currency in [usd, eur]`, dollars and euros have separate totals.
- A limit can't be used on a path with a `{param}`, because each object would get its own total.
- A file can't make a total cover several providers or several endpoints.

### action

| Action | Meaning |
|---|---|
| `deny` | The call is not made. |
| `require_approval` | The call waits until a person approves it. |
| `log` | The call goes through and is recorded. Use it to learn how often something happens before deciding to stop it. |

There is no way to allow a call, change it, or switch another policy off. A policy can only make an agent do less.

### examples

```yaml
examples:
  - call: POST /v1/payouts
    body: { amount: 4000, currency: usd }
    before:
      - call: POST /v1/payouts
        body: { amount: 4000, currency: usd }
        times: 2
        ago: 1h
    expect: require_approval
```

- `call` is a method and a filled-in path: `DELETE /v1/customers/cus_123`, not `{customer}`.
- `body` is the request body, if any.
- `before` lists calls made earlier, for policies with a `limit`. Each has a `call`, an optional `body`, `times` (default 1) and `ago` (default `1s`).
- `expect` is the policy's own `action`, or `allowed` for a call it lets through.
- Every policy needs at least one example it catches and one it lets through. A good allowed example is close to the caught one: the same path with another method, or a nearby path.
- Examples test their own policy only. An allowed example may be caught by another policy in the file.
- `log` examples must show the call was matched, so `expect: log` means "recorded".

## Checks before a file is accepted

1. The file follows this format and `schema.json`.
2. Every example gives the result it expects.
3. Every `match` path, and the method for it, exists in the provider's spec pinned in [specs.yaml](specs.yaml).
4. Every `when` field and `limit` sum field exists in the request body of every matched endpoint, with a type that fits the value.
5. A changed policy doesn't become weaker without a reviewer agreeing to it. Weaker means a narrower match, a higher threshold or a milder action.
6. The provider has a page in [guidelines/](../guidelines) that lists every policy in the file and says what it is based on. The page isn't part of the format: readers of policy files never need it.

## Changes to this format

- A new optional key that readers may ignore needs no new version.
- Anything a reader must understand to apply a policy correctly needs a new `format` number. A reader refuses a file with a format it doesn't know.
