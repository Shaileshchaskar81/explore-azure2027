# Infrastructure

Terraform for the platform ([ADR 0005](../docs/adr/0005-iac-terraform.md)). Needs Terraform 1.17 or later.

| Folder | What it creates | Who runs it |
|---|---|---|
| `bootstrap/` | State storage, `rg-sre-tfstate`, an empty `rg-sre-dev`, the pipeline identity | A subscription Owner, once, from a laptop |
| `envs/dev/` | Network, Key Vault, Log Analytics, service identities | The GitHub pipeline |

## Bootstrap (once)

In Git Bash, signed in with `az login`:

```bash
export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
cd infra/bootstrap
terraform init
terraform plan -out=bootstrap.tfplan
terraform apply bootstrap.tfplan
```

The state of this step stays in `infra/bootstrap/terraform.tfstate` on the laptop. It is ignored by git and must not be committed.

## GitHub setup (once)

Create an environment named `dev` with:

- yourself as required reviewer;
- deployments allowed from `main` only;
- these environment secrets:

| Secret | Value |
|---|---|
| `AZURE_CLIENT_ID` | `terraform output -raw pipeline_client_id` |
| `AZURE_TENANT_ID` | `az account show --query tenantId -o tsv` |
| `AZURE_SUBSCRIPTION_ID` | `az account show --query id -o tsv` |
| `TFSTATE_STORAGE_ACCOUNT` | `terraform output -raw state_storage_account` |

## Deploy and destroy

In GitHub, open **Actions**:

- **Infrastructure deploy (dev)**, then **Run workflow**, then approve the run.
- **Infrastructure destroy (dev)**, type `destroy`, then approve the run.

A rebuilt Key Vault gets a new name. The old one stays soft-deleted for 7 days, at no cost.
