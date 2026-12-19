# Cloud Desktop Community Edition

A private, independently authored ComplianceAide reference project for running a Windows desktop pilot in **your own cloud account**. Choose either cloud; neither path depends on the other or on a ComplianceAide subscription.

| Path | What you get | What you still do |
| --- | --- | --- |
| [Azure](docs/azure.md) | Bicep foundation for a pooled Azure Virtual Desktop deployment: workspace, desktop app group, host pool, network and diagnostics | Add a Windows session host in Azure, configure Microsoft Entra access, and prove sign-in |
| [Google Cloud](gcp/README.md) | Terraform foundation for a private Windows VM with Identity-Aware Proxy (IAP) access | Grant pilot access, configure Windows sign-in and review the VM; it is not a managed VDI broker or a multi-user service |
| [Evidence and SSP starter](evidence/README.md) | Read-only inventory capture plus offline rendering from a small manifest | Verify the actual system, supply evidence references, and have an owner review the output |

## Start here

1. Read the [pilot and cost checklist](docs/pilot-checklist.md).
2. Pick one provider above and start with a sandbox and fictional data. Review the plan before creating any resources.
3. Run the acceptance tests in the checklist, then [generate a draft evidence packet](evidence/README.md).

**Do not put CUI or customer data in this starter deployment.** It is not a CMMC assessment, FedRAMP authorization, System Security Plan approval, or proof that any Azure or Google service is in a particular authorized boundary. Commercial clouds only in this release. Azure Government and Google Cloud Assured Workloads are not validated paths. No deployments are run by this repository's CI.

## Project boundaries

Included: infrastructure source, operator guidance, a testable evidence renderer, and offline/build validation. Not included: tenant policies, endpoint enrollment and licensing, managed profiles or file shares, tested backups, Windows session validation, or an authorization package ready for submission. The GCP pilot and Azure AVD are different designs, not equivalent services.

Inspired by the customer-owned model described in the [Hermathena Community Edition public overview](https://github.com/hermathenalabs/community-edition). This is not a fork or an Azure/GCP port of their source. No upstream code, templates, or assets are included. No public redistribution rights are granted by this private repo.
