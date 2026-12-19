# A small, safe pilot

Start with one sandbox, one Windows test desktop, a consenting test account, and fabricated records. Do not upload real audit artifacts or enable real users until you have a reviewed boundary, licensing, and a data-handling decision.

## Before you create anything

- Get the resource owner to confirm region, billing, network addressing, cloud account, identity group, and allowed data. Check Windows/remote desktop licensing for your users and edition.
- Budget **compute while running**, disk while stopped, reserved/public egress IPs, NAT, log ingestion/retention, backups and egress. Azure also has per-user licensing considerations. See [Azure AVD costs](https://learn.microsoft.com/azure/virtual-desktop/understand-estimate-costs), [Google Cloud VM pricing](https://cloud.google.com/compute/vm-instance-pricing), and [Cloud NAT pricing](https://cloud.google.com/nat/pricing).
- Review the plan. Document exactly what will be created, which traffic is allowed, where logs go, which approvals are required, and who will tear it down.

## Before anyone calls it usable

| Check | Proof to retain privately |
| --- | --- |
| Right account and region | Target subscription/project and resource inventory |
| No direct internet RDP/SSH | Effective rules and review of each VM NIC; try the documented approved path |
| Allowed user succeeds | Sign-in and a harmless session action from a managed client |
| Unapproved user is refused | A negative test with an authorized test identity |
| Session redirection and egress are controlled | Tests of clipboard, disk/USB, browser downloads, and a prohibited outbound destination |
| Logs are usable | A recent sign-in and one pilot activity correlated to retained audit records |
| Data is recoverable if in scope | Actual recovery on test data, not just a screenshot of a backup setting |

Record operator, date and evidence reference. Prefer internal record labels over resource IDs or URL tokens. Review gaps and dependencies separately from the generated draft SSP.

## Teardown and rollback

Record any evidence you are approved to keep, revoke pilot access, and verify log-retention obligations before changing the environment. Retire only the dedicated pilot resources after operator approval. On Azure review the full group inventory including any hosts you added manually; on GCP review a destroy plan and separately account for IAM changes made outside Terraform. Check that disks, static IPs, NAT, logging, and any backup retention no longer generate unexpected charges. Don't delete a shared resource group/project.
