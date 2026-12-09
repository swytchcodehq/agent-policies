## What risk does this cover?

<!-- What goes wrong when an agent makes these calls without this policy? -->

## Checklist

- [ ] Paths and field names are copied from the provider's API spec, and `spec` names the version checked.
- [ ] Each policy has an example it catches and one it lets through, close to the caught one.
- [ ] Amounts name a currency, and say whether they are in cents.
- [ ] `providers/<provider>/README.md` lists each policy in the overview and in detail, labels it a provider requirement, provider recommendation or project recommendation, and links the docs it rests on. The root README counts are updated.
- [ ] This doesn't make an existing policy weaker (narrower match, higher threshold, milder action, or removal). If it does, say why and add the `weakening` label.
