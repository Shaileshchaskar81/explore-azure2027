# Cost governance (Kuber), P0 slice

A monthly budget on the Azure subscription with email alerts. It only notifies: nothing is stopped, changed or deleted when a threshold is crossed.

Scope and reasons: [ADR 0001](../docs/adr/0001-kuber-cost-governance-placement.md) and [story 1.2](../docs/stories/1.2.story.md). Terraform is provisional until decision D4 (Bicep or Terraform).

## What it creates

| Resource | Name | Notes |
|---|---|---|
| Resource group | `rg-sre-cost` | Central India |
| Action group | `ag-sre-cost` | One email receiver |
| Subscription budget | `budget-sre-monthly` | INR 2200 a month (about US$25). Alerts at 50, 80 and 100% of actual spend, and 100 and 110% of forecast |

## Run it

You need Terraform 1.3 or later, the Azure CLI signed in with `az login`, and rights to create budgets on the subscription.

PowerShell:

```powershell
cd cost-governance/terraform/envs/prod
$env:ARM_SUBSCRIPTION_ID = az account show --query id -o tsv
$env:TF_VAR_alert_email = Read-Host "Alert email"
terraform init
terraform plan -out cost.tfplan
terraform apply cost.tfplan
```

## Test the alert

In the Azure portal, open **Monitor > Alerts > Action groups > ag-sre-cost > Test**, choose the **Budget** sample and the email receiver, and check the inbox.

## State

State is a local file in `envs/prod`. It contains the subscription ID and the alert email, so Git ignores it. Keep it: without it Terraform no longer knows about these resources. A remote backend comes later (epic E11).

## Remove it

```powershell
terraform destroy
```

## Limits

- A budget does not cap spending.
- Cost data can lag by several hours or more, so alerts are not immediate.
