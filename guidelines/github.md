# GitHub

The policies in [providers/github.yaml](../providers/github.yaml) block deleting repositories and organizations, and hold visibility, access, branch protection, secrets, keys, releases, merges and production deployments for a person's approval. This page covers what GitHub recommends that a per-call policy can't enforce.

## Tokens

- **Use a GitHub App or a fine-grained personal access token, limited to the repositories the agent works on and the permissions it needs.** GitHub's permission model is the first limit; these policies come after it. *(GitHub recommendation)*
- **Give tokens an expiry date, and revoke them when the agent no longer needs them.** *(GitHub recommendation)*
- **Keep workflow credentials to the least privilege required.** Anyone with write access to a repository can read its Actions secrets, and anyone who can start a workflow can reach its environment. *(GitHub recommendation)*

## Protect branches with rulesets

Branch and tag names often contain slashes (`heads/feature/login`). A `{ref}` placeholder in a policy matches one path segment, so policies can't reliably catch force pushes or branch deletions through `PATCH` and `DELETE /repos/{owner}/{repo}/git/refs/{ref}`. Use repository rulesets or branch protection instead: block force pushes and deletions on the branches that matter, and require pull request reviews. The `branch-protection-changes-need-approval` policy then stops the agent loosening them.

## Workflow files

The contents API takes the file path as one placeholder (`/repos/{owner}/{repo}/contents/{path}`), and a path like `.github/workflows/deploy.yml` spans several segments, so a policy can't single out workflow files. Protect `.github/workflows/` with a ruleset or CODEOWNERS, and require reviews for changes to it.

## Rate limits and retries

GitHub has primary and secondary rate limits. On a `403` or `429` with `retry-after` or `x-ratelimit-reset`, wait before retrying. Don't retry calls that create things (issues, comments, releases) blindly, because the first attempt may have succeeded.

## Thresholds and names

`production-deployments-need-approval` matches environments named `production` and `prod`. If yours has another name, add it to the policy in your project.

## What these policies don't cover

- Pushing commits, which happens over Git, not the REST API.
- The GraphQL API, which sends every request to one endpoint.
- Issues, comments and pull requests. They are visible but easy to correct; add a `log` policy if you want a record.

## Sources

- [GitHub REST API](https://docs.github.com/en/rest)
- [Fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [GitHub Apps](https://docs.github.com/en/apps/creating-github-apps)
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [Secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)
- [Rate limits for the REST API](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)

Reviewed 2026-12-09.
