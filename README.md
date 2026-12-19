# Cloud Desktop Community Edition

Two ways to start a Windows desktop pilot in your own cloud account. Choose Azure for a desktop delivered through Azure Virtual Desktop (AVD), or Google Cloud for one private Windows VM for an administrator. Neither needs a ComplianceAide subscription.

**Status: starter.** The [infrastructure and evidence checks](https://github.com/TheComplianceAide/cloud-desktop-community-edition/actions/runs/50489794384) passed without cloud credentials. No Azure or Google Cloud deployment, Windows sign-in, or production data handling has been verified.

| Choose | This repo sets up | You still need to do |
| --- | --- | --- |
| [Azure Virtual Desktop](docs/azure.md) | A pooled host pool, desktop app group, workspace, private host subnet, outbound NAT, and diagnostics | Add a Windows session host and authorized users, configure Entra sign-in, and prove a desktop opens |
| [Google Cloud](gcp/README.md) | One Windows Server VM without a public IP, with firewall access for an Identity-Aware Proxy (IAP) RDP tunnel | Approve the Google and Windows sign-ins separately, verify activation, and operate the VM; this is not a multi-user desktop service |
| [Evidence starter](evidence/README.md) | An offline evidence summary and draft System Security Plan (SSP) | Review actual evidence privately and mark anything you could not verify |

## Start here

1. Read the [guide index](docs/README.md) and [before-you-start checklist](docs/00-before-you-start.md).
2. Read [what stays on the bill](docs/01-costs.md) before planning either deployment.
3. Follow the guide for your provider. Use [day-one checks](docs/02-day-one.md) to verify access, then keep the [operations and teardown guide](docs/03-operate-and-teardown.md) handy.

**Synthetic data only.** Do not use this starter with CUI or customer records. It does not grant authorization or establish FedRAMP or CMMC compliance. These templates target commercial clouds; Azure Government and Google Cloud Assured Workloads are not supported deployment paths here. File sharing, profiles, backups, endpoint management, and production policy are not provisioned.

## Repository map

- [infra/](infra/) and [bin/azure-plan](bin/azure-plan): Azure template and preview wrapper.
- [gcp/](gcp/): Google Cloud Terraform, examples, and provider-mock tests.
- [evidence/](evidence/): fictional fixtures, optional read-only collection, and offline reports.
- [tests/](tests/): offline evidence and command guardrails.

The customer-owned approach and plain-language guide structure are inspired by the [Hermathena Community Edition public overview](https://github.com/hermathenalabs/community-edition). This is an independent project; it contains no Hermathena source or templates. The repository is public, but no open-source license has been selected.
