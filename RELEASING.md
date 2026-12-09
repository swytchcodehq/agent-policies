# Releasing

A release is every provider's file in one file, `recommended-policies.json`, signed with an Ed25519 key. `swytchcode policy add --recommended <provider>` downloads the newest release from the Swytchcode API, or from this repo's releases when that fails, and checks its signature against public keys built into the CLI. The API only keeps a copy: it can't sign anything. A release that isn't signed by one of those keys is refused, so nobody can change what users import by editing `main` or by serving another file.

## Publishing a release

Push a tag from `main`:

```sh
git tag v2026.12.1
git push origin v2026.12.1
```

The [release workflow](.github/workflows/release.yml) then:

1. checks every file in `providers/` (structure and examples) and writes the release file. If any file has a problem, nothing is released;
2. waits for a maintainer to approve the `release` environment;
3. signs the file with openssl and checks the signature;
4. publishes `recommended-policies.json` and `recommended-policies.json.sig` as a GitHub Release;
5. copies that release to the Swytchcode API, which checks the signature before keeping it.

If the copy fails, the GitHub Release is already out and the CLI falls back to it. Run the job again to retry the copy: it leaves the published release as it is and uploads its files.

Users get the new policies the next time they run `swytchcode policy add --recommended <provider>`. Policies already in their project are never changed.

## One-time setup

### The signing key

This key signs recommended policies only. It is not the key that signs approvals or policy bundles.

1. Create it on a trusted machine:
   ```sh
   openssl genpkey -algorithm ed25519 -out signing-key.pem
   ```
2. Print the public key in the form the CLI reads:
   ```sh
   openssl pkey -in signing-key.pem -pubout -outform DER | tail -c 32 | base64
   ```
3. Choose a key id, such as `rp-1`.
4. In this repo's settings:
   - under **Environments**, create `release` with required reviewers (the policy maintainers), and add the secret `SIGNING_KEY` with the content of `signing-key.pem`;
   - under **Variables**, add `SIGNING_KEY_ID` with the key id.
5. In the CLI's release settings (GitLab CI/CD variables), set `RECOMMENDED_POLICY_PUBLIC_KEYS` to `<key id>:<public key>`. Several keys are separated by commas. CLI releases built after this trust the key.
6. On the Swytchcode API, set `RECOMMENDED_POLICY_PUBLIC_KEYS` to the same value, so it accepts releases signed with the key.
7. Keep `signing-key.pem` offline, or delete it. It must never be committed.

### The upload token

The release job copies each release to the Swytchcode API with a token that can only upload releases.

1. Create it: `openssl rand -hex 32`.
2. On the Swytchcode API, set `RECOMMENDED_POLICIES_UPLOAD_TOKEN` to it.
3. In the `release` environment of this repo, add it as the secret `SWYTCHCODE_UPLOAD_TOKEN`.
4. To copy releases to another Swytchcode API, such as staging, set the variable `SWYTCHCODE_API_URL`.

Without the token the job still publishes the GitHub Release, and warns that it didn't copy it. A leaked token lets someone upload only releases signed with a trusted key, so the worst it allows is re-uploading a real one; replace it anyway.

### Repo settings

- Once a swytchcode npm release has `policy lint` and `policy release`, set `CLI_VERSION` to it in `check.yml`, `drift.yml` and `release.yml`. Until then the workflows build the CLI from the commit in `CLI_COMMIT`, from https://gitlab.com/swytchcode/cli, which works only if that repo's code is readable without signing in.
- Protect `v*` tags so only maintainers can push them.
- Make the `check` job required on `main`.

## Replacing or revoking a key

To replace a key, add the new public key to `RECOMMENDED_POLICY_PUBLIC_KEYS` next to the old one, in the CLI's release settings and on the Swytchcode API, and release the CLI. Once most users have that CLI, switch `SIGNING_KEY` and `SIGNING_KEY_ID` to the new key.

If a key leaks, revoke its id through Swytchcode's signed policy bundles, which every CLI checks. A CLI that has learnt of the revocation refuses releases signed with that key, even if the key is built into it, and the Swytchcode API stops accepting uploads signed with it.
