# What this costs to run

A pilot can cost money before anybody signs in. Use the actual sandbox region and currency in the calculators. These templates have not been run against a live account; there is no measured bill or promised price.

| What to estimate | Azure | Google Cloud |
| --- | --- | --- |
| Running | Session host hours and eligible Windows/AVD entitlement when you add a host | VM hours and Windows Server charges once the idle or active VM is running |
| After you stop | Disks, logs, retained backups and network resources can still cost money; confirm Azure host is deallocated, not just shut down in Windows | Persistent disks, logs, retained backups and optional NAT can still cost money |
| Network and logs | NAT and its public IP are in the foundation; outbound data and log ingestion/retention vary | NAT is off by default; account for VPC logs, outbound usage and NAT if separately enabled |

A budget alert tells you when spending crosses a threshold; it isn't a hard cap. Start with one test host. Record who is responsible for shutting it down, who reviews retained disks and logs, and when you will remove the sandbox. No automatic desktop shutdown is configured in this starter. If considering Azure scaling, review [the scaling-plan prerequisites](https://learn.microsoft.com/azure/virtual-desktop/autoscale-create-assign-scaling-plan) and validate cold starts and coverage before adopting it.

Start with Microsoft's [AVD cost components](https://learn.microsoft.com/azure/virtual-desktop/understand-estimate-costs) and [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/), or the [Google Cloud calculator](https://cloud.google.com/products/calculator) and [Cloud NAT pricing](https://cloud.google.com/nat/pricing).
