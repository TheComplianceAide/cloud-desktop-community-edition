# After day one: operate or remove the pilot

## Keep a useful pilot running

1. Review user access, host/image updates, unexpected egress, logs and idle costs on a schedule set by the sandbox owner. Confirm the audit log actually captures your sample event.
2. Before changing the Azure template, compare it with the live settings. In an [ARM incremental deployment](https://learn.microsoft.com/azure/azure-resource-manager/templates/deployment-modes#incremental-mode), omitted settings on a declared resource can reset. Review portal-added sign-in and redirection settings and do not add unrelated subnets to the template-owned VNet.
3. Keep application data out of boot disks. Managed profiles and file sharing are separate decisions, not configured integrations. Choose storage authorization, access, retention and recovery first; test with synthetic files before growing the pilot.
4. The Google Cloud lab boot disk auto-deletes with its VM. If keeping any data matters, use an approved retention location and prove you can recover it. A screenshot of a backup isn't a restore test.

## Tear down without deleting someone else's work

- Revoke the pilot-only identities and grants after approved evidence is retained. Review approval and retention before deleting anything.
- **Azure:** Inventory the dedicated pilot resource group including any manually added session host and disks. Check for resources with independent owners or retention before approving a deletion. Do not delete a shared group.
- **Google Cloud:** Review a Terraform destroy plan using the same target and state. Account separately for out-of-band access grants, snapshots and any logging resources not managed in the module. Do not delete a shared project.
- **Both:** Check the resource inventory and subsequent billing for leftover disks, outbound networking, logs and backups. Record who verified cleanup; close the pilot only when residual resources are explained.
