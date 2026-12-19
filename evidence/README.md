# Build an offline evidence summary

From the repository root (Python 3.9+; standard library only):

```bash
umask 077
python3 evidence/render.py evidence/example.json --out ./evidence-output
```

For the Google Cloud desktop profile, use `evidence/example-gcp.json` and a different output directory. The two profiles list distinct checks; they do not certify equivalent controls or deployments.

The output path must not already exist and its parent must already exist. The tool writes an evidence summary and an incomplete SSP starter. This is **offline**; it does not connect to a cloud service, export raw inventory, validate an operator's evidence, or assert CUI readiness, CMMC compliance, or authorization. The Government cloud label is only a filing label, not validation of any infrastructure deployment. Do not commit operational input or output. Keep real review manifests and rendered packets outside this checkout in approved private storage.

## Create your own input

The example uses fictional review results. For an operator review, make a copy in approved private storage and change `kind` to `operator-review`. Review each signal using your authorized account and document what was actually checked, as of the date below. Store screenshots, exports and reviewer notes separately in restricted storage. Do not paste Azure resource JSON, identifiers, secrets, user details, customer records, or URLs into the manifest; arbitrary fields and values are rejected.

Top-level fields (all required): `version` (integer `1`), `cloud` (`AzureCloud`, `AzureUSGovernment`, or `GoogleCloud`), `asOf` (ISO calendar date), `kind` (`synthetic`, `operator-review`, or `inventory-snapshot`) and `observations` (list, may be empty). Each observation has a unique `signal` and a `result` (`seen`, `not-seen`, or `unverified`). Include exactly one `source` for a reviewed observation; do not include a source for an unverified one. An omitted signal is also unverified.

### Azure Virtual Desktop

| Signal | Allowed source | What to review |
| --- | --- | --- |
| `host-pool-present` | `azure-resource-inventory` | AVD resource inventory for the reviewed scope. |
| `no-session-host-public-ip` | `azure-network-review` | Session-host NICs and public IP associations. |
| `no-public-admin-ingress` | `azure-network-review` | Effective network rules and external reachability paths. |
| `phishing-resistant-auth-required` | `entra-policy-review` | Targeted and enforced Conditional Access policy; verify exclusions. |
| `test-user-session-succeeded` | `avd-session-test` | Desktop launch using an authorized synthetic test user. |
| `avd-test-log-received` | `azure-monitor-test` | Arrival of a synthetic event in the expected destination. |
| `test-restore-succeeded` | `restore-drill` | Result of an isolated recovery drill. |

### Google Cloud desktop

| Signal | Allowed source | What to review |
| --- | --- | --- |
| `test-desktop-present` | `gcp-asset-inventory` | Desktop VM and network inventory in the reviewed scope. |
| `no-desktop-external-ip` | `gcp-network-review` | VM NICs and all external IP associations. |
| `no-public-desktop-ingress` | `gcp-network-review` | Effective firewall policy, paths and routes. |
| `desktop-access-scoped` | `gcp-access-review` | Desktop access grants, including inherited IAM and exceptions. |
| `test-desktop-session-succeeded` | `gcp-session-test` | Authorized synthetic user desktop launch. |
| `gcp-test-log-received` | `gcp-logging-test` | Synthetic event arrival in the expected destination. |
| `test-restore-succeeded` | `restore-drill` | Result of an isolated recovery drill. |

No IDs, URLs, free-form notes or evidence bytes are accepted. A positive observation does not prove a control is met. A negative observation means it was checked and not seen; it is different from a check that never ran.

On POSIX, packet directories and files are created with owner-only permissions (0700/0600, subject to umask). On other platforms use a destination whose ACL already limits access. If a destination can be written by other users, choose a more restricted parent directory. Review outputs before sharing even though the data model is intentionally small.

## Run tests

```bash
python3 -m unittest discover -s tests -p 'test_evidence*.py' -v
```

## Generate an inventory draft from an existing pilot

Use an approved, read-only identity. The optional collector asks an authenticated CLI only for a single resource. It writes a new owner-only manifest with allowlisted, binary observations, no resource names/IDs or raw provider response. It does not create resources or change permissions. Run through the workspace your organization approves for this metadata.

    python3 evidence/collect.py azure --subscription "$SUBSCRIPTION_ID" --tenant "$TENANT_ID" --resource-group "$RESOURCE_GROUP" --prefix tcapilot --out /private/path/azure-manifest.json
    python3 evidence/collect.py gcp --project "$PROJECT_ID" --zone "$ZONE" --instance "$VM_NAME" --out /private/path/gcp-manifest.json
    python3 evidence/render.py /private/path/azure-manifest.json --out /private/path/azure-packet

Azure records host-pool presence only. Google Cloud records VM presence and, if all returned NICs are unambiguously IPv4-only, checks for external access configurations on that VM. Neither survey checks the rest of the environment, routing, identities, session behavior, or controls. Review the inventory before using it. To add tested results, make a private operator-review manifest and record the relevant reviewer evidence separately. Do not commit real manifests or packets.
