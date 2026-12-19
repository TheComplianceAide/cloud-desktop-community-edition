# Cloud Desktop Community Edition

> [!IMPORTANT]
> If your project requires Azure Government, stop here. The current Azure scripts target commercial Azure only and are not the Azure Government release. The Google Cloud scripts are a separate commercial admin lab, not an Assured Workloads deployment. Neither path is approved here for government-controlled data.

**Build a small Windows desktop lab in your own Azure or Google Cloud account, then prove who can connect and document what you checked.**

This is a do-it-yourself kit for IT admins evaluating cloud desktops. It gives you infrastructure templates, step-by-step setup instructions, and a tool that turns your observations into an evidence summary and a draft System Security Plan (SSP). You run it in your own sandbox. No ComplianceAide account or subscription is required.

[**Start with Azure**](docs/azure.md) · [**Start with Google Cloud**](gcp/README.md) · [**Try the sample report without a cloud account**](#try-it-without-a-cloud-account)

![Illustration of a desktop between two clouds: a server cluster on one side and a single server on the other.](docs/images/cloud-desktop-hero.jpg)

## What do I get?

| If you want to… | Start here | What you should expect |
| --- | --- | --- |
| Give a test user a Windows desktop through a managed service | [Azure Virtual Desktop](docs/azure.md) | The template builds the Azure workspace, desktop pool, private network, and diagnostics. **You add the Windows host and approved users** before anyone can open a desktop. |
| Let an administrator connect to a private Windows VM on Google Cloud | [Google Cloud admin lab](gcp/README.md) | Terraform builds **one Windows Server VM with no public IP**. You grant access to Google’s authenticated tunnel and set up Windows sign-in separately. This is not a staff desktop service. |
| See what an evidence packet looks like | [Offline evidence walkthrough](evidence/README.md) | Generate a sample evidence summary and draft SSP from fictional observations. Missing checks stay marked unverified. |

## Follow the pilot from start to finish

1. **Prepare a sandbox.** Choose the provider, name the person who can approve changes, and check permissions, region, tools, and licensing. Use an empty environment and fictional data. [Before you start →](docs/00-before-you-start.md)
2. **Estimate costs before deployment.** Price the desktop or VM, network, logs, and anything that can keep billing after you stop the session. Agree on a stop date. [Cost checklist →](docs/01-costs.md)
3. **Preview, then build.** Follow the commands in the [Azure guide](docs/azure.md) or [Google Cloud guide](gcp/README.md). Inspect the plan first; applying it can create billable resources. On Azure, finish by registering a host and assigning a pilot user. On Google Cloud, finish by opening the tunnel and signing in to Windows.
4. **Prove that access works.** Open the desktop with an approved test identity. Then confirm an unapproved identity is denied. Check that the VM is not publicly reachable and that the expected logs arrive. [Day-one checks and fixes →](docs/02-day-one.md)
5. **Save what you verified, then clean up.** Write down the checks that passed and leave the untested ones open. When you’re done, remove the sandbox resources you no longer need and check for lingering charges. [Evidence packet →](evidence/README.md) · [Operations and teardown →](docs/03-operate-and-teardown.md)

## Try it without a cloud account

Clone or [download this repository](https://github.com/TheComplianceAide/cloud-desktop-community-edition/archive/refs/heads/main.zip), open a terminal in the extracted folder, and run this with Python 3.9 or newer. The output directory must not already exist.

```bash
python3 evidence/render.py evidence/example.json --out ./evidence-output
```

Open **`evidence-output/evidence.md`** to see the checks and **`evidence-output/ssp-starter.md`** to see the draft plan. This example uses fictional data. It does not connect to a cloud, create resources, or cost anything to run locally.

## What’s verified today?

**Starter release.** [Offline template and evidence checks passed](https://github.com/TheComplianceAide/cloud-desktop-community-edition/actions/runs/50489794384). Neither provider’s live deployment, Windows sign-in, nor recovery has been verified for this kit. Backups, shared files, persistent user profiles, and endpoint management are not included.

> [!IMPORTANT]
> Use commercial-cloud sandboxes and synthetic data only. Do not upload CUI or customer records. Azure Government and Google Cloud Assured Workloads are not supported here. A generated evidence packet is not an ATO or a claim of FedRAMP or CMMC compliance.

[Full operator guide](docs/README.md) · [Azure templates](infra/) · [Google Cloud templates](gcp/) · [Offline tests](tests/)

This independent project takes inspiration from the documentation approach in [Hermathena Community Edition](https://github.com/hermathenalabs/community-edition). It contains no Hermathena code or templates. The repository is public; no open-source license has been selected.
