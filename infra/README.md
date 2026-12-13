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

- **Infrastructure plan (dev)**, then **Run workflow**, then approve the run. It only shows what a deploy would change.
- **Infrastructure deploy (dev)**, then **Run workflow**, then approve the run.
- **Infrastructure destroy (dev)**, type `destroy`, then approve the run.

A rebuilt Key Vault gets a new name. The old one stays soft-deleted for 7 days, at no cost.

## The pilot app

The deploy workflow has one optional input, **pilot_image_tag**: the commit ID of the pilot images to run. Leave it empty and only the base environment is built; the two pilot apps are not created. Set it and both apps run exactly that code.

1. Merge a change under `pilot/`. The **Pilot build** workflow pushes two images to GitHub Container Registry, tagged with the commit ID.
2. Once, in GitHub (your profile, **Packages**), open `sre-pilot-shop-web` and `sre-pilot-shop-orders`, and under **Package settings** change visibility to **Public**. New packages start private, and Container Apps pulls public images without a password.
3. Run **Infrastructure deploy (dev)** with that commit ID as `pilot_image_tag`.

The address of `shop-web` appears in the deploy output as `pilot_web_url`. Try `/checkout`.

## Test faults

From your laptop, after `az login`: `python pilot/faults.py on slow-dependency --minutes 20`, `python pilot/faults.py status` and `python pilot/faults.py off`. A fault ends by itself when its time is up, and any deploy sets it back to `none`. The answer key is `pilot/faults/faults.yaml`.
