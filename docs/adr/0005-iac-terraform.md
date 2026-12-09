# ADR 0005: Terraform for infrastructure as code

- **Status:** Proposed (decision made by Shailesh on 2026-12-10; this document still needs his sign-off)
- **Date:** 2026-12-10
- **Decision:** D4 ([#11](https://github.com/Shaileshchaskar81/explore-azure2027/issues/11))
- **Deciders:** Shailesh Chaskar (product owner)
- **Sign-off:** pending, issue [#23](https://github.com/Shaileshchaskar81/explore-azure2027/issues/23)
- **Signed off by / on:** not yet signed off

## Context

Every Azure resource in this project is created from code. The next P0 step is a `dev` environment deployed from a GitHub Actions pipeline, so the language has to be chosen now. Story 1.2 already used Terraform provisionally ([ADR 0001](0001-kuber-cost-governance-placement.md)): the budget alert was planned and applied successfully.

## Options considered

| Option | For | Against |
|---|---|---|
| **Terraform** | Already working in this repo. Widely used across clouds, so the skill transfers. Works with the Azure Developer CLI (`azd`) | State has to be stored and protected. New Azure features can arrive in the provider later than in Bicep |
| **Bicep** | Azure-native, no state file, first to support new Azure features. The default path for `azd` | Azure only. Story 1.2 would have to be rewritten |

## Decision

Use **Terraform** with the `azurerm` provider (4.x) for all infrastructure. Where `azurerm` does not yet support an Azure AI Foundry feature, use the `azapi` provider for that resource rather than switching languages.

## Consequences

- The story 1.2 code is kept. It is no longer provisional.
- The pipeline needs **remote state**: a storage account with Entra ID access only, created by a small bootstrap step before the `dev` environment. Local state stays for the budget slice until it is migrated.
- GitHub Actions signs in with OIDC (no stored keys).
- Terraform on the development machine is 1.3.6, which is old. Upgrade it, and pin the same version in CI, when the `dev` environment story starts.
- `azd` support for Terraform has to be checked when `azd` is first introduced.
- The architecture diagram's "ARM/Bicep/Terraform" remediation actions will use Terraform.
