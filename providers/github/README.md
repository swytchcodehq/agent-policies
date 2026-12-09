# GitHub

Recommended safety policies for AI agents using the GitHub REST API. They are conservative starting points: review them and change what doesn't fit your application.

**Machine-readable rules:** [policies.yaml](policies.yaml), 17 policies, checked against GitHub's REST API description (`github rest-api-description api.github.com 1.1.4`). Calls no policy covers are allowed.

## Policy overview

| Policy | Recommendation | Reason | Basis |
|---|---|---|---|
| [Agents can't delete repositories](#no-repo-deletion) | Deny | Deleting a repository removes its code, issues and team permissions. GitHub can restore some deleted repositories within 90 days, but not all. | Project recommendation |
| [Agents can't delete organizations](#no-org-deletion) | Deny | Deleting an organization deletes every repository in it. | Project recommendation |
| [Transferring a repository needs approval](#repo-transfer-needs-approval) | Require approval | The new owner takes control of the repository and decides who can see and change it. | Project recommendation |
| [Making a repository public needs approval](#making-repo-public-needs-approval) | Require approval | The code, its history and anything committed by mistake become visible to everyone who can visit GitHub. | Project recommendation |
| [Setting a repository's private flag to false needs approval](#unsetting-private-needs-approval) | Require approval | The older private field makes a repository public just like visibility does. | Project recommendation |
| [Changing organization settings needs approval](#org-settings-need-approval) | Require approval | Organization settings decide the default access every member has to every repository, and who can create, fork or publish them. | Project recommendation |
| [Changing branch protection or rulesets needs approval](#branch-protection-changes-need-approval) | Require approval | Protections stop force pushes, unreviewed merges and deleted branches. An agent that can loosen them can then do all of those. | Project recommendation |
| [Merging pull requests and branches needs approval](#merging-needs-approval) | Require approval | A merge puts the agent's changes, or someone else's, on a branch that may deploy or ship. | Project recommendation |
| [Publishing, changing or deleting releases needs approval](#releases-need-approval) | Require approval | Releases are what users download and install, and a release can trigger publishing workflows. | Project recommendation |
| [Adding or removing people and teams needs approval](#access-changes-need-approval) | Require approval | These calls decide who can read and change repositories, and removing someone can lock out the person who should fix a problem. | Project recommendation |
| [Adding deploy keys or SSH keys needs approval](#new-keys-need-approval) | Require approval | Whoever holds the private half of a new key can read, and often push to, the code without a password or token. | Project recommendation |
| [Setting or deleting Actions, Dependabot and Codespaces secrets needs approval](#secret-changes-need-approval) | Require approval | Workflows use these secrets to deploy and publish. Replacing one can send a workflow's credentials or output somewhere else, and deleting one breaks it. | Project recommendation |
| [Changing Actions permissions and deployment environments needs approval](#actions-settings-need-approval) | Require approval | These settings decide which actions can run and which reviews a deployment waits for. | Project recommendation |
| [Adding repository or organization webhooks needs approval](#webhooks-need-approval) | Require approval | A webhook sends repository events, including code changes and issue contents, to any URL. | Project recommendation |
| [Deployments to production need approval](#production-deployments-need-approval) | Require approval | A production deployment changes what customers use. | Project recommendation |
| [Starting workflows is logged](#workflow-runs-are-logged) | Log | A started workflow can build, deploy or publish with the repository's secrets, so it is worth knowing how often an agent does it. | Project recommendation |
| [Creating public gists needs approval](#public-gists-need-approval) | Require approval | A public gist can be found by anyone, so pasted code, logs or keys leak. | Project recommendation |

**Basis:** a *provider requirement* is something the provider's terms or docs require. A *provider recommendation* is a practice the provider recommends. A *project recommendation* is a conservative default this repository proposes; each one links the provider docs it rests on, where there are any.

## Additional recommendations

### Tokens

- **Use a GitHub App or a fine-grained personal access token, limited to the repositories the agent works on and the permissions it needs.** GitHub's permission model is the first limit; these policies come after it. *(GitHub recommendation)*
- **Give tokens an expiry date, and revoke them when the agent no longer needs them.** *(GitHub recommendation)*
- **Keep workflow credentials to the least privilege required.** Anyone with write access to a repository can read its Actions secrets, and anyone who can start a workflow can reach its environment. *(GitHub recommendation)*

### Protect branches with rulesets

Branch and tag names often contain slashes (`heads/feature/login`). A `{ref}` placeholder in a policy matches one path segment, so policies can't reliably catch force pushes or branch deletions through `PATCH` and `DELETE /repos/{owner}/{repo}/git/refs/{ref}`. Use repository rulesets or branch protection instead: block force pushes and deletions on the branches that matter, and require pull request reviews. The `branch-protection-changes-need-approval` policy then stops the agent loosening them.

### Workflow files

The contents API takes the file path as one placeholder (`/repos/{owner}/{repo}/contents/{path}`), and a path like `.github/workflows/deploy.yml` spans several segments, so a policy can't single out workflow files. Protect `.github/workflows/` with a ruleset or CODEOWNERS, and require reviews for changes to it.

### Rate limits and retries

GitHub has primary and secondary rate limits. On a `403` or `429` with `retry-after` or `x-ratelimit-reset`, wait before retrying. Don't retry calls that create things (issues, comments, releases) blindly, because the first attempt may have succeeded.

## Thresholds and names

`production-deployments-need-approval` matches environments named `production` and `prod`. If yours has another name, add it to the policy in your project.

## What these policies don't cover

- Pushing commits, which happens over Git, not the REST API.
- The GraphQL API, which sends every request to one endpoint.
- Issues, comments and pull requests. They are visible but easy to correct; add a `log` policy if you want a record.

## Policies in detail

### `no-repo-deletion`

**Deny.** Agents can't delete repositories.

- **Calls:** `DELETE /repos/{owner}/{repo}`
- **Why:** Deleting a repository removes its code, issues and team permissions. GitHub can restore some deleted repositories within 90 days, but not all.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Deleting a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository): Deleting a repository permanently deletes team permissions, and the action cannot be undone. Some deleted repositories can be restored within 90 days.
- **Source:** [Restoring a deleted repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository), section "About repository restoration": A deleted repository can be restored within 90 days, unless it was part of a fork network that is not empty.

### `no-org-deletion`

**Deny.** Agents can't delete organizations.

- **Calls:** `DELETE /orgs/{org}`
- **Why:** Deleting an organization deletes every repository in it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Deleting an organization account](https://docs.github.com/en/organizations/managing-organization-settings/deleting-an-organization-account), section "About deletion of your organization account": Deleting an organization permanently removes all repositories, forks of private repositories, wikis, issues, pull requests and project or organization pages.

### `repo-transfer-needs-approval`

**Require approval.** Transferring a repository needs approval.

- **Calls:** `POST /repos/{owner}/{repo}/transfer`
- **Why:** The new owner takes control of the repository and decides who can see and change it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [REST API endpoints for repositories](https://docs.github.com/en/rest/repos/repos#transfer-a-repository), section "Transfer a repository": The transfer continues asynchronously. Transferring a personal repository to another user needs the new owner to accept.

### `making-repo-public-needs-approval`

**Require approval.** Making a repository public needs approval.

- **Calls:** `PATCH /repos/{owner}/{repo}`
- **When:** `visibility` is public
- **Why:** The code, its history and anything committed by mistake become visible to everyone who can visit GitHub.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Setting repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility), section "Changing from private to public": The code will be visible to everyone who can visit GitHub.

### `unsetting-private-needs-approval`

**Require approval.** Setting a repository's private flag to false needs approval.

- **Calls:** `PATCH /repos/{owner}/{repo}`
- **When:** `private` is false
- **Why:** The older private field makes a repository public just like visibility does.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Setting repository visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility), section "Changing from private to public": The code will be visible to everyone who can visit GitHub.

### `org-settings-need-approval`

**Require approval.** Changing organization settings needs approval.

- **Calls:** `PATCH /orgs/{org}`
- **Why:** Organization settings decide the default access every member has to every repository, and who can create, fork or publish them.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Repository roles for an organization](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization), section "Repository roles for organizations": Organization owners set the base permissions every member has to the organization's repositories.

### `branch-protection-changes-need-approval`

**Require approval.** Changing branch protection or rulesets needs approval.

- **Calls:** `PUT /repos/{owner}/{repo}/branches/{branch}/protection`, `DELETE /repos/{owner}/{repo}/branches/{branch}/protection`, `POST /repos/{owner}/{repo}/rulesets`, `PUT /repos/{owner}/{repo}/rulesets/{ruleset_id}`, `DELETE /repos/{owner}/{repo}/rulesets/{ruleset_id}`, `POST /orgs/{org}/rulesets`, `PUT /orgs/{org}/rulesets/{ruleset_id}`, `DELETE /orgs/{org}/rulesets/{ruleset_id}`
- **Why:** Protections stop force pushes, unreviewed merges and deleted branches. An agent that can loosen them can then do all of those.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets): Rulesets control how people interact with branches and tags, for example requiring signed commits and blocking force pushes.

### `merging-needs-approval`

**Require approval.** Merging pull requests and branches needs approval.

- **Calls:** `PUT /repos/{owner}/{repo}/pulls/{pull_number}/merge`, `POST /repos/{owner}/{repo}/merges`
- **Why:** A merge puts the agent's changes, or someone else's, on a branch that may deploy or ship.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.

### `releases-need-approval`

**Require approval.** Publishing, changing or deleting releases needs approval.

- **Calls:** `POST /repos/{owner}/{repo}/releases`, `PATCH /repos/{owner}/{repo}/releases/{release_id}`, `DELETE /repos/{owner}/{repo}/releases/{release_id}`
- **Why:** Releases are what users download and install, and a release can trigger publishing workflows.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases): Releases are deployable software iterations you can package and make available for a wider audience to download and use.

### `access-changes-need-approval`

**Require approval.** Adding or removing people and teams needs approval.

- **Calls:** `PUT /repos/{owner}/{repo}/collaborators/{username}`, `DELETE /repos/{owner}/{repo}/collaborators/{username}`, `PUT /orgs/{org}/memberships/{username}`, `DELETE /orgs/{org}/memberships/{username}`, `DELETE /orgs/{org}/members/{username}`, `PUT /orgs/{org}/outside_collaborators/{username}`, `DELETE /orgs/{org}/outside_collaborators/{username}`, `PUT /orgs/{org}/teams/{team_slug}/memberships/{username}`, `DELETE /orgs/{org}/teams/{team_slug}/memberships/{username}`, `PUT /orgs/{org}/teams/{team_slug}/repos/{owner}/{repo}`, `DELETE /orgs/{org}/teams/{team_slug}/repos/{owner}/{repo}`
- **Why:** These calls decide who can read and change repositories, and removing someone can lock out the person who should fix a problem.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Repository roles for an organization](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization), section "Repository roles for organizations": A person's role on a repository decides what they can read, write and administer there.

### `new-keys-need-approval`

**Require approval.** Adding deploy keys or SSH keys needs approval.

- **Calls:** `POST /repos/{owner}/{repo}/keys`, `POST /user/keys`
- **Why:** Whoever holds the private half of a new key can read, and often push to, the code without a password or token.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Managing deploy keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys), section "Deploy keys": Deploy keys are read-only by default. Deploy keys with write access can do the same as an organization member with admin access.

### `secret-changes-need-approval`

**Require approval.** Setting or deleting Actions, Dependabot and Codespaces secrets needs approval.

- **Calls:** `PUT /repos/{owner}/{repo}/actions/secrets/{secret_name}`, `DELETE /repos/{owner}/{repo}/actions/secrets/{secret_name}`, `PUT /orgs/{org}/actions/secrets/{secret_name}`, `DELETE /orgs/{org}/actions/secrets/{secret_name}`, `PUT /repos/{owner}/{repo}/dependabot/secrets/{secret_name}`, `DELETE /repos/{owner}/{repo}/dependabot/secrets/{secret_name}`, `PUT /orgs/{org}/dependabot/secrets/{secret_name}`, `DELETE /orgs/{org}/dependabot/secrets/{secret_name}`, `PUT /repos/{owner}/{repo}/codespaces/secrets/{secret_name}`, `DELETE /repos/{owner}/{repo}/codespaces/secrets/{secret_name}`, `PUT /orgs/{org}/codespaces/secrets/{secret_name}`, `DELETE /orgs/{org}/codespaces/secrets/{secret_name}`
- **Why:** Workflows use these secrets to deploy and publish. Replacing one can send a workflow's credentials or output somewhere else, and deleting one breaks it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions), section "Using secrets": Anyone with write access to a repository has read access to all its secrets, and credentials used in workflows should have the least privileges required.

### `actions-settings-need-approval`

**Require approval.** Changing Actions permissions and deployment environments needs approval.

- **Calls:** `PUT /repos/{owner}/{repo}/actions/permissions`, `PUT /orgs/{org}/actions/permissions`, `PUT /repos/{owner}/{repo}/environments/{environment_name}`, `DELETE /repos/{owner}/{repo}/environments/{environment_name}`
- **Why:** These settings decide which actions can run and which reviews a deployment waits for.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Managing environments for deployment](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment), section "Deployment protection rules": Environments can require reviewers to approve a job before it deploys.

### `webhooks-need-approval`

**Require approval.** Adding repository or organization webhooks needs approval.

- **Calls:** `POST /repos/{owner}/{repo}/hooks`, `POST /orgs/{org}/hooks`
- **Why:** A webhook sends repository events, including code changes and issue contents, to any URL.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [About webhooks](https://docs.github.com/en/webhooks/about-webhooks): Webhooks deliver data about events, such as pushes and issue changes, to a server you choose whenever they happen.

### `production-deployments-need-approval`

**Require approval.** Deployments to production need approval.

- **Calls:** `POST /repos/{owner}/{repo}/deployments`
- **When:** `environment` is one of production, prod
- **Why:** A production deployment changes what customers use.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** none. No provider page states this directly; it follows from what the call does.
- **Note:** Environment names differ between teams. Add yours if production has another name.

### `workflow-runs-are-logged`

**Log.** Starting workflows is logged.

- **Calls:** `POST /repos/{owner}/{repo}/actions/workflows/{workflow_id}/dispatches`, `POST /repos/{owner}/{repo}/dispatches`
- **Why:** A started workflow can build, deploy or publish with the repository's secrets, so it is worth knowing how often an agent does it.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions), section "Using secrets": Any user who can start a workflow has access to its environment, so keep the sensitive information in it to a minimum.

### `public-gists-need-approval`

**Require approval.** Creating public gists needs approval.

- **Calls:** `POST /gists`
- **When:** `public` is true
- **Why:** A public gist can be found by anyone, so pasted code, logs or keys leak.
- **Basis:** Project recommendation. Last checked 2026-12-09.
- **Source:** [Creating gists](https://docs.github.com/en/get-started/writing-on-github/editing-and-sharing-content-with-gists/creating-gists), section "About gists": Public gists show up in Discover, where people can browse new gists as they are created. Secret gists aren't private either.

## Official sources

- [GitHub REST API](https://docs.github.com/en/rest)
- [Fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [GitHub Apps](https://docs.github.com/en/apps/creating-github-apps)
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [Secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)
- [Rate limits for the REST API](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)

Reviewed 2026-12-09.
