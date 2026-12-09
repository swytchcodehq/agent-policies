# Salesforce

**Status: planned. Guidance only, no machine-readable policies yet.** Salesforce doesn't publish one OpenAPI 3 spec for the REST API, and every org has its own base URL (`https://<my-domain>.my.salesforce.com`), while a policy file names one fixed `api_base`. A Salesforce file needs a way to name the org's own URL first.

## Access

- **Run the agent as an integration user with a permission set limited to the objects and fields it needs.** Salesforce profiles, permission sets and sharing rules are the first limit on what the agent can see and change.
- **Give the connected app the narrowest OAuth scopes**, such as `api` without `full` or `refresh_token` unless needed, and set the policies that decide which users can use it.
- **Turn on Event Monitoring or Field Audit Trail** if you need a record of what the agent changed.

## Calls to hold for approval

Candidates for a future file, to hold in your own project until then:

- Deleting records (`DELETE /services/data/vXX.X/sobjects/{sObject}/{id}`), and composite or collection calls that change many records in one request.
- Bulk API 2.0 jobs (`/services/data/vXX.X/jobs/ingest`), which change or delete records by the thousand. Queries in bulk (`/jobs/query`) export data.
- Changing ownership (`OwnerId`) and permission set or profile assignments.

## Limits

Orgs have a daily API request limit shared by every integration. A looping agent can use it up and stop other integrations. Watch `/services/data/vXX.X/limits`.

## Official sources

- [REST API Developer Guide](https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/)
- [Bulk API 2.0](https://developer.salesforce.com/docs/atlas.en-us.api_asynch.meta/api_asynch/)
- [Salesforce Security Guide](https://developer.salesforce.com/docs/atlas.en-us.securityImplGuide.meta/securityImplGuide/)
- [OAuth tokens and scopes](https://help.salesforce.com/s/articleView?id=sf.remoteaccess_oauth_tokens_scopes.htm&type=5)
- [API request limits](https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/intro_limits.htm)

Reviewed 2026-12-09.
