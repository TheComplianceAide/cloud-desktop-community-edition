# Before you start

## Pick the job you need done

Choose [Azure](azure.md) if you need a pilot for a brokered Windows desktop. The template builds the foundation, not the host. Choose [Google Cloud](../gcp/README.md) if you need a private Windows Server VM for a named administrator. An RDP tunnel is not a managed desktop service. Neither route is cleared for real evidence or protected data.

## Have these ready

- A dedicated commercial sandbox that the cloud owner authorizes you to use, with billing, region and quota checked. Never use a shared customer network or existing production group as a shortcut.
- One permitted test user and one test identity without the permissions you're checking. Use fictional files and a managed client. Keep the operator and user roles separate.
- An owner for the network and identity settings, a budget, a cleanup date, and a private folder for test receipts. Check the Windows licensing for your intended usage, not just whether a VM image is available.
- Azure: Bash and Azure CLI with Bicep. Google Cloud: Terraform, Google Cloud CLI and an RDP client. Follow the exact versions and setup in the provider guide.

**Stop before apply** if the account, subscription or project, region, intended resources, allowed access, or costs can't be verified. A syntax check or a successful preview does not authorize deployment.
