# Azure: stand up a desktop pilot

> [!IMPORTANT]
> Commercial reference only. Do not use this guide for an Azure Government project. A separate Azure Government deployment guide and verification are required.

This path starts with the AVD control plane and network. Bicep does **not** create or register a Windows session host. Expect an empty desktop feed or failed connection until the session host and its users are provisioned.

## 1. Prepare

Use a dedicated empty **commercial Azure** sandbox resource group. Confirm Microsoft Entra tenant, subscription, region (both AVD metadata and VM/image availability), licensing, and vCPU quota. Have a group for pilot users and a separate administrator role. Check registration of `Microsoft.DesktopVirtualization`, `Microsoft.Network`, `Microsoft.OperationalInsights` and `Microsoft.Insights`; `Microsoft.Compute` is needed when you add a VM. Have an authorized operator review any missing registrations; the preview does not register providers. Review the candidate architecture with whoever owns the tenant; the scripts do not change tenants, enroll devices, create groups, or turn on other services.

Prerequisites: Azure CLI with a recent Bicep CLI and Bash. On a system with Azure CLI but not Bicep, have the operator install it via the [official Bicep setup instructions](https://learn.microsoft.com/azure/azure-resource-manager/bicep/install). Authenticate yourself and explicitly select the matching Azure cloud/subscription.

    az cloud show --query name -o tsv
    az account show --query '{subscription:id,tenant:tenantId}' -o json
    az bicep build --file infra/main.bicep --stdout >/dev/null

## 2. Preview

Replace the example values. This checks the target cloud and tenant, verifies the resource group exists, then runs Azure Resource Manager what-if. It never invokes deploy/create. The group name, tenant ID, deployment input, and what-if results are internal.

    bin/azure-plan "$SUBSCRIPTION_ID" "$TENANT_ID" "$RESOURCE_GROUP" tcapilot eastus2

Check CIDRs against any networks you may connect, inspect output for deletes or changes to existing resources, and verify pricing and quota. Use a new prefix and empty group; don't apply to an existing customer network.

## 3. Apply manually after review

The following is an **operator action**, not part of CI. It creates billable resources and should be run only after the plan has been reviewed. The example uses the default network ranges; if you override them, use identical parameters in preview and apply. Do not save Windows admin credentials or registration tokens in Git.

    az deployment group create --subscription "$SUBSCRIPTION_ID" \
      --resource-group "$RESOURCE_GROUP" --template-file infra/main.bicep \
      --parameters prefix=tcapilot location=eastus2

## 4. Add and verify a Windows session host

- In Azure Virtual Desktop, open the created host pool and choose **Session hosts → Add**. Use the normal, standard host-pool workflow and the subnet produced by Bicep. Follow [Microsoft’s supported host registration process](https://learn.microsoft.com/azure/virtual-desktop/add-session-hosts-host-pool?pivots=host-pool-standard&tabs=portal).
- Choose a supported Windows 11 Enterprise multi-session image, a licensed pilot, Microsoft Entra join, and **no inbound public ports or VM public IP**. Azure's portal configures the supported Entra sign-in extension. Use a separate authorized path for any required admin access; do not open RDP/SSH to the internet.
- Follow [Entra joined session host requirements](https://learn.microsoft.com/azure/virtual-desktop/azure-ad-joined-session-hosts) and [Entra single sign-on setup](https://learn.microsoft.com/azure/virtual-desktop/configure-single-sign-on). Assign **Desktop Virtualization User** at the desktop application group and **Virtual Machine User Login** to approved test users at the narrowest workable scope (VMs, or the dedicated host resource group). Do not grant administrative login to pilot users. Confirm Conditional Access and MFA in the identity sign-in logs.
- Confirm the host is **Available** and connect as a permitted test user with Windows App. Verify a user outside the pilot cannot access the desktop. Test device/clipboard/drive restrictions and host logging rather than assuming Azure policy or defaults enforce them. Review [AVD network requirements](https://learn.microsoft.com/azure/virtual-desktop/required-fqdn-endpoint), and restrict outbound destinations through an approved firewall or proxy before relying on this environment. NAT provides egress, not destination filtering.

Profile persistence, file storage, endpoint security, backups, least-privilege operator access, and production licensing are separate design and validation steps. Use the [pilot checklist](pilot-checklist.md) for verification and teardown.
