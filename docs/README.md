# Cloud Desktop Community Edition: operator guide

> [!IMPORTANT]
> Azure Government is the required Azure target for the government edition. The existing Azure instructions below are a commercial reference only; do not run them for an Azure Government project. The Google Cloud path is a commercial lab, not an Assured Workloads deployment.

**Set up a small Windows desktop lab in a cloud account you own.** This guide takes you from choosing the right setup to opening a test desktop, checking who can connect, and cleaning up. [Read the project overview and try a free offline example](../README.md).

- **Azure:** Use this if you want a desktop delivered through Azure Virtual Desktop. The template builds the workspace, desktop pool, private network, and diagnostics. You add a Windows session host and approve the test users.
- **Google Cloud:** Use this if you want one private Windows Server VM for an administrator. You connect through Google’s authenticated tunnel and sign in to Windows separately. This is not a multi-user desktop service.

## Start here

| Step | What to do | What you’ll have when you finish |
| --- | --- | --- |
| 1 | [Prepare a sandbox](00-before-you-start.md) | A provider, empty sandbox, approved scope, and named owner |
| 2 | [Estimate running and idle costs](01-costs.md) | A cost estimate and a stop date before creating anything |
| 3 | Follow either the [Azure desktop guide](azure.md) or the [Google Cloud admin lab guide](../gcp/README.md) | A reviewed plan and the steps to open a test desktop |
| 4 | [Verify access and troubleshoot](02-day-one.md) | Evidence that an approved person can connect and an unapproved person cannot |
| 5 | [Make a draft evidence packet](../evidence/README.md) | A report that distinguishes what you verified from what you didn’t |
| 6 | [Operate the lab or tear it down](03-operate-and-teardown.md) | A handoff or cleanup record, including any resources still billing |

> [!IMPORTANT]
> This kit is for fictional data in commercial-cloud sandboxes. Offline checks have passed; live deployment, sign-in, and recovery are unverified. Do not use it for CUI, customer records, or as proof of compliance.
