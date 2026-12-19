# Google Cloud: private Windows administration lab

This independent Google Cloud path creates one commercial Compute Engine Windows Server 2022 VM for authorized lab administration with synthetic data. It is **not** a managed desktop broker, multi-user deployment, CUI environment, authorization, or CMMC validation. It does not reproduce Azure Virtual Desktop. Do not add end users, real evidence, or production files.

The VM has no public IP or attached service account and uses Secure Boot, vTPM, and integrity monitoring. One ingress rule permits TCP 3389 from Google's IAP TCP-forwarding range to the VM's network tag; SSH and direct internet RDP are not opened. Require authorized, MFA-protected Google identities. IAP authenticates the tunnel, not the Windows account. Do not reuse the network tag on other hosts. Review inherited organization and project firewall/IAM grants; they can change effective access. VPC Flow Logs sample at 50%, and IAP ingress logging is enabled at the firewall. This is not complete session or access logging; review IAP audit-log settings, retention, alerts and log-reader permissions separately.

## 1. Plan without provisioning

Use an isolated, billing-enabled sandbox with Compute Engine and IAP APIs already enabled (`compute.googleapis.com`, `iap.googleapis.com`). Use Terraform 1.11+, Google Cloud CLI, and an RDP client. An authorized operator needs permissions for the resources in the plan; ordinary desktop operators do not need provisioning permissions. Use Application Default Credentials through an approved identity or impersonation, not a downloaded service-account key.

From the repository root:

```sh
cp gcp/example.tfvars gcp/lab.tfvars  # edit with your sandbox project ID
gcloud auth login
gcloud auth application-default login
terraform -chdir=gcp init
terraform -chdir=gcp validate
terraform -chdir=gcp plan -var-file=lab.tfvars -out=lab.tfplan
```

Check project, region and zone, instance count, lack of an external address/attached service account, IAP source CIDR, and optional outbound NAT before an authorized operator runs `terraform -chdir=gcp apply lab.tfplan`. Keep state and binary plans private; they are excluded from version control. For a shared lab use an approved protected remote state backend before first apply. Pin an approved exact image before a reproducible rollout; the sample follows Google's current Windows Server 2022 image family.

## 2. Grant access and open the desktop

1. In Google Cloud Console under **Security → Identity-Aware Proxy → SSH and TCP Resources**, select the new VM. Grant **IAP-secured Tunnel User** only to an approved operator/group **on this VM**, with IAM condition `destination.port == 3389`. Follow the [IAP permissions details](https://docs.cloud.google.com/iap/docs/using-tcp-forwarding#permissions_details) for the additional read permissions used by `start-iap-tunnel`. Do not grant project Owner or project-wide instance administrator just to tunnel. A delegated password-bootstrap operator needs separate appropriate access to the instance; this repository grants neither permission.
2. Wait for the VM guest to finish setup. In a private terminal with no screen recording or output capture, bootstrap a dedicated local admin credential with Google's [Windows credential workflow](https://docs.cloud.google.com/compute/docs/instances/windows/generating-credentials). Use your project ID and the Terraform outputs. The password prints to the terminal; use an approved password vault and do not save it in Terraform or evidence. Do not share the password or reuse admin credentials for ordinary work.
3. Open a loopback tunnel from an approved endpoint. Open the desktop in a trusted client at `127.0.0.1:13389`; verify the Windows server certificate using your approved trust path, not a blanket exception. Close the tunnel when finished. Disable RDP drive/clipboard/printer redirection in your client and enforce it on the host before use beyond the lab.

```sh
PROJECT_ID='your-sandbox-project-id'
VM_NAME="$(terraform -chdir=gcp output -raw instance_name)"
ZONE="$(terraform -chdir=gcp output -raw instance_zone)"
gcloud compute reset-windows-password "$VM_NAME" --project="$PROJECT_ID" --zone="$ZONE" --user='desktoplab-admin'
gcloud compute start-iap-tunnel "$VM_NAME" 3389 --project="$PROJECT_ID" --zone="$ZONE" --local-host-port=127.0.0.1:13389
```

Check that an approved operator can reach the intended VM, a non-authorized principal cannot, the VM has no public IP or attached service account, and the expected firewall and audit signals are visible. Inspect instance networking and identity in the console or run `gcloud compute instances describe "$VM_NAME" --project="$PROJECT_ID" --zone="$ZONE" --format="yaml(networkInterfaces.accessConfigs,networkInterfaces.ipv6AccessConfigs,serviceAccounts,shieldedInstanceConfig)"`. Record observations (not passwords, sensitive IDs, or client evidence) in your private evidence manifest. Manual cloud tests are required; repository tests mock provider operations and do not verify login, licensing, or policy in a live project.

## 3. Activation, patching, licensing and cost

- Windows Server on-demand licensing is charged with Compute Engine. This lab is for one administrator, not staff desktops. Confirm applicable Microsoft licensing/RDS CALs before any multi-user or non-administrative deployment. See the [Google Cloud Microsoft licensing FAQ](https://docs.cloud.google.com/compute/docs/instances/windows/ms-licensing-faq).
- Subnet Private Google Access and Google's default route are retained to reach the [Windows activation endpoint](https://docs.cloud.google.com/compute/docs/instances/windows/creating-managing-windows-instances#kms-server). Verify DNS and TCP 1688 from the VM, and activation status locally. If organization routes or firewall policies override this path, use the official KMS route instructions. Do not give the VM a public IP to fix activation.
- NAT is **off** by default. Normal public Windows Update needs approved egress. Use your organization's patch relay/proxy, or approve an explicit NAT window with `enable_nat = true` and review effective egress first. NAT is not a URL allowlist. This module does not implement patch schedules, endpoint monitoring agents, directory join, application allowlisting, file sharing, backups, hardened OS policies or central Windows event collection.
- Estimate hours for compute and Windows licensing, 80 GB of persistent disk, Cloud Logging, outbound data and optional Cloud NAT via the [Google Cloud Pricing Calculator](https://cloud.google.com/products/calculator). Stopping the VM does not remove disks, logs or optional NAT resources. Before destructive cleanup, review `terraform -chdir=gcp plan -destroy -var-file=lab.tfvars` and retain approved records. The managed boot disk auto-deletes with the VM.

## Offline checks

```sh
terraform -chdir=gcp fmt -check -recursive
terraform -chdir=gcp init -backend=false -input=false
terraform -chdir=gcp validate
terraform -chdir=gcp test
```
