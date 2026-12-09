# GitHub

The policies in [policies/github.yaml](../policies/github.yaml) block deleting repositories and organizations, and hold visibility, access, branch protection, secrets, keys, releases, merges and production deployments for a person's approval. This page covers what GitHub recommends that a per-call policy can't enforce.

## Policies

[policies/github.yaml](../policies/github.yaml) has 17 policies. "Swytchcode default" means GitHub doesn't ask for this rule itself: we chose it, and the link shows what in GitHub's docs it rests on.

- **`no-repo-deletion`** (blocked). Agents can't delete repositories. Swytchcode default. [Deleting a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository): Deleting a repository permanently deletes team permissions, and the action cannot be undone. Some deleted repositories can be restored within 90 days. [Restoring a deleted repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository): A deleted repository can be restored within 90 days, unless it was part of a fork network that is not empty.
- **`no-org-deletion`** (blocked). Agents can't delete organizations. Swytchcode default. [Deleting an organization account](https://docs.github.com/en/organizations/managing-organization-settings/deleting-an-organization-account): Deleting an organization permanently removes all repositories, forks of private repositories, wikis, issues, pull requests and project or organization pages.
- **`repo-transfer-needs-approval`** (needs approval). Transferring a repository needs approval. Swytchcode default. [REST API endpoints for repositories](https://docs.github.com/en/rest/repos/repos#transfer-a-repository): The transfer continues asynchronously. Transferring a personal repository to another user needs the new owner to accept.
- **`making-repo-public-needs-approval`** (needs approval). Making a repository public needs approval. Swytchcode default. [Setting repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility): The code will be visible to everyone who can visit GitHub.
- **`unsetting-private-needs-approval`** (needs approval). Setting a repository's private flag to false needs approval. Swytchcode default. [Setting repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility): The code will be visible to everyone who can visit GitHub.
- **`org-settings-need-approval`** (needs approval). Changing organization settings needs approval. Swytchcode default. [Repository roles for an organization](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization): Organization owners set the base permissions every member has to the organization's repositories.
- **`branch-protection-changes-need-approval`** (needs approval). Changing branch protection or rulesets needs approval. Swytchcode default. [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets): Rulesets control how people interact with branches and tags, for example requiring signed commits and blocking force pushes.
- **`merging-needs-approval`** (needs approval). Merging pull requests and branches needs approval. Swytchcode default. No provider page states this risk directly. It follows from what the call does.
- **`releases-need-approval`** (needs approval). Publishing, changing or deleting releases needs approval. Swytchcode default. [About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases): Releases are deployable software iterations you can package and make available for a wider audience to download and use.
- **`access-changes-need-approval`** (needs approval). Adding or removing people and teams needs approval. Swytchcode default. [Repository roles for an organization](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization): A person's role on a repository decides what they can read, write and administer there.
- **`new-keys-need-approval`** (needs approval). Adding deploy keys or SSH keys needs approval. Swytchcode default. [Managing deploy keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys): Deploy keys are read-only by default. Deploy keys with write access can do the same as an organization member with admin access.
- **`secret-changes-need-approval`** (needs approval). Setting or deleting Actions, Dependabot and Codespaces secrets needs approval. Swytchcode default. [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions): Anyone with write access to a repository has read access to all its secrets, and credentials used in workflows should have the least privileges required.
- **`actions-settings-need-approval`** (needs approval). Changing Actions permissions and deployment environments needs approval. Swytchcode default. [Managing environments for deployment](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment): Environments can require reviewers to approve a job before it deploys.
- **`webhooks-need-approval`** (needs approval). Adding repository or organization webhooks needs approval. Swytchcode default. [About webhooks](https://docs.github.com/en/webhooks/about-webhooks): Webhooks deliver data about events, such as pushes and issue changes, to a server you choose whenever they happen.
- **`production-deployments-need-approval`** (needs approval). Deployments to production need approval. Swytchcode default. Environment names differ between teams. Add yours if production has another name.
- **`workflow-runs-are-logged`** (logged). Starting workflows is logged. Swytchcode default. [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions): Any user who can start a workflow has access to its environment, so keep the sensitive information in it to a minimum.
- **`public-gists-need-approval`** (needs approval). Creating public gists needs approval. Swytchcode default. [Creating gists](https://docs.github.com/en/get-started/writing-on-github/editing-and-sharing-content-with-gists/creating-gists): Public gists show up in Discover, where people can browse new gists as they are created. Secret gists aren't private either.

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
