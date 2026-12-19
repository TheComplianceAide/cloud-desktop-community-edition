# Day one: prove you can use the desktop

Work through this with synthetic data only. Keep screenshots and timestamps privately; never put tokens, passwords, tenant details or customer evidence in GitHub.

| Checkpoint | Azure Virtual Desktop | Google Cloud Windows admin lab |
| --- | --- | --- |
| You reached the intended host | In AVD, the enrolled host shows **Available**; inspect the VM NIC and effective network policy | Verify project, zone and VM, no external address, and the authorized IAP tunnel reaches that VM |
| Allowed person gets in | The pilot user can see the published desktop and sign in to Windows | The named operator gets a tunnel and then signs in to Windows with the separate named Windows identity |
| Unapproved person stays out | Test an identity lacking the assignment and confirm an app assignment alone doesn't provide VM sign-in | Record an IAP-denied attempt separately from a permitted tunnel with a denied Windows login |
| Logs tell the same story | Check broker and Entra records, plus any separately configured Windows event collection | Check IAP audit and Windows sign-in records separately; network flow entries aren't user sign-in records |
| What can leave the session | Check clipboard in both directions, drive/USB redirection, printers, downloads and outbound access with fictional data | Apply the same tests to the RDP client and host; NAT settings alone don't control data leaving the session |

## If it doesn't work

- **Azure desktop missing:** Check tenant, desktop app-group assignment and its workspace registration. **Desktop appears but fails to open:** check host health, VM Login role, SSO/Conditional Access logs and [AVD endpoint connectivity](https://learn.microsoft.com/azure/virtual-desktop/check-access-validate-required-fqdn-endpoint).
- **Google Cloud tunnel fails:** Check the scoped IAP grant, effective firewall and VM status. **Tunnel opens but Windows refuses:** check the separate Windows account and guest agent. For activation, follow the [provider guide](../gcp/README.md#3-activation-patching-licensing-and-cost); don't add a public IP as a workaround.
- **Logs missing:** Check data sources, destinations, permissions and ingestion delay. Windows guest events are not enabled by the templates. Mark the check unverified if you cannot find the relevant event.

Stop if unauthorized access succeeds or sensitive data can leave unexpectedly. Don't onboard real users or data. Use the [private evidence workflow](../evidence/README.md) to record what you actually observed.
