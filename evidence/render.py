#!/usr/bin/env python3
"""Render a deliberately small, offline cloud-desktop evidence packet and SSP starter."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import sys

MAX_BYTES = 64 * 1024
CLOUDS = {
    "AzureCloud": "Azure commercial",
    "AzureUSGovernment": "Azure US Government",
    "GoogleCloud": "Google Cloud",
}
SOURCES = {
    "azure-resource-inventory": "Azure resource inventory",
    "azure-network-review": "Azure network configuration review",
    "entra-policy-review": "Microsoft Entra policy and assignment review",
    "azure-monitor-test": "Azure Monitor ingestion test",
    "avd-session-test": "Synthetic AVD user-session test",
    "gcp-asset-inventory": "Google Cloud resource inventory",
    "gcp-network-review": "Google Cloud VPC and VM configuration review",
    "gcp-access-review": "Google Cloud IAM and access-policy review",
    "gcp-session-test": "Synthetic Google Cloud desktop-session test",
    "gcp-logging-test": "Google Cloud Logging ingestion test",
    "restore-drill": "Documented synthetic restore drill",
}
# Per signal, only the listed sources can support an observation. An observation
# records what was checked, not the security or sufficiency of the design.
SIGNALS = {
    "host-pool-present": (
        "AVD host pool present in inventory",
        {"azure-resource-inventory"},
        "Record the host pool, application group and workspace in the system boundary.",
    ),
    "no-session-host-public-ip": (
        "Reviewed session-host NICs have no public IP",
        {"azure-network-review"},
        "Verify NICs and effective network rules for all in-scope session hosts.",
    ),
    "no-public-admin-ingress": (
        "Reviewed network path denies public RDP and SSH",
        {"azure-network-review"},
        "Review effective rules and reachability, including peering, load balancers and exceptions.",
    ),
    "phishing-resistant-auth-required": (
        "Reviewed policy requires phishing-resistant authentication for test users",
        {"entra-policy-review"},
        "Verify policy enforcement, included applications and users, and exclusions.",
    ),
    "test-user-session-succeeded": (
        "Synthetic test user launched an authorized desktop session",
        {"avd-session-test"},
        "Test login as an allowed user, denial as an unassigned user, and session restrictions.",
    ),
    "avd-test-log-received": (
        "A synthetic AVD event reached the expected Azure Monitor destination",
        {"azure-monitor-test"},
        "Verify routing, ingest, alerting and retention against the organization's requirements.",
    ),
    "test-restore-succeeded": (
        "A synthetic restore succeeded in an isolated test environment",
        {"restore-drill"},
        "Rehearse and document the recovery of the desktop and approved file service.",
    ),
}
GCP_SIGNALS = {
    "test-desktop-present": (
        "Desktop VM present in the reviewed resource inventory",
        {"gcp-asset-inventory"},
        "Record the VM, project, access route and network in the system boundary.",
    ),
    "no-desktop-external-ip": (
        "Reviewed desktop VM NICs have no external IP",
        {"gcp-network-review"},
        "Check every in-scope NIC, external IPv4 and IPv6, and forwarding rules.",
    ),
    "no-public-desktop-ingress": (
        "Reviewed network path denies public RDP and SSH",
        {"gcp-network-review"},
        "Check effective firewall policy, routes and allowed access paths.",
    ),
    "desktop-access-scoped": (
        "Reviewed desktop-access grants only cover designated test users",
        {"gcp-access-review"},
        "Review inherited IAM grants, access-policy enforcement and exclusions.",
    ),
    "test-desktop-session-succeeded": (
        "Synthetic test user launched an authorized desktop session",
        {"gcp-session-test"},
        "Verify access as an approved user and denial as an unassigned test user.",
    ),
    "gcp-test-log-received": (
        "A synthetic event reached the expected Cloud Logging destination",
        {"gcp-logging-test"},
        "Verify routing, inclusion, retention and review procedures.",
    ),
    "test-restore-succeeded": SIGNALS["test-restore-succeeded"],
}


def cloud_signals(cloud):
    return GCP_SIGNALS if cloud == "GoogleCloud" else SIGNALS


RESULTS = {
    "seen": "Observed",
    "not-seen": "Checked; not observed",
    "unverified": "Not verified",
}


def exact_keys(obj, keys, field):
    if type(obj) is not dict or obj.keys() != keys:
        raise ValueError(f"{field} must contain exactly the documented fields")


def choice(value, allowed, field):
    if type(value) is not str or value not in allowed:
        raise ValueError(f"unsupported {field}")
    return value


def no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def no_nonfinite(_):
    raise ValueError("non-finite numbers are not allowed")


def calendar_date(value):
    if type(value) is not str or len(value) != 10:
        raise ValueError("asOf must be YYYY-MM-DD")
    try:
        result = date.fromisoformat(value)
    except ValueError:
        raise ValueError("asOf must be a valid YYYY-MM-DD date") from None
    if result.isoformat() != value:
        raise ValueError("asOf must be YYYY-MM-DD")
    return result.isoformat()


def read_manifest(path):
    with path.open("rb") as manifest:
        raw = manifest.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("manifest exceeds the 64 KiB limit")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates,
                         parse_constant=no_nonfinite)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise ValueError("manifest must be well-formed UTF-8 JSON") from None
    exact_keys(obj, {"version", "cloud", "asOf", "kind", "observations"}, "manifest")
    if type(obj["version"]) is not int or obj["version"] != 1:
        raise ValueError("manifest version must be 1")
    choice(obj["cloud"], CLOUDS, "cloud")
    choice(obj["kind"], {"synthetic", "operator-review", "inventory-snapshot"}, "manifest kind")
    calendar_date(obj["asOf"])
    signals = cloud_signals(obj["cloud"])
    observations = obj["observations"]
    if type(observations) is not list or len(observations) > len(signals):
        raise ValueError("observations must be a list with at most one entry per signal")
    by_signal = {}
    inventory_signals = {
        "AzureCloud": {"host-pool-present"},
        "GoogleCloud": {"test-desktop-present", "no-desktop-external-ip"},
    }
    if obj["kind"] == "inventory-snapshot" and obj["cloud"] not in inventory_signals:
        raise ValueError("inventory collection is not supported for this cloud")
    for obs in observations:
        if type(obs) is not dict:
            raise ValueError("each observation must be an object")
        signal = choice(obs.get("signal"), signals, "signal for cloud")
        result = choice(obs.get("result"), RESULTS, "result")
        if obj["kind"] == "inventory-snapshot" and signal not in inventory_signals[obj["cloud"]]:
            raise ValueError("manual verification is required for this signal")
        if signal in by_signal:
            raise ValueError("each signal may appear only once")
        if result == "unverified":
            exact_keys(obs, {"signal", "result"}, "unverified observation")
        else:
            exact_keys(obs, {"signal", "result", "source"}, "reviewed observation")
            choice(obs["source"], signals[signal][1], "source for signal")
        by_signal[signal] = obs
    return obj, by_signal


def render(obj, by_signal):
    provenance = {
        "synthetic": "**Synthetic example. No real environment was assessed.**",
        "operator-review": "**Operator-entered observations. This tool did not query a cloud service or verify them.**",
        "inventory-snapshot": "**Inventory snapshot only. No user-session, policy, log, or restore test was performed.**",
    }[obj["kind"]]
    common = [provenance, "", f"Cloud: {CLOUDS[obj['cloud']]}  ",
              f"Review date: {obj['asOf']}", ""]
    platform = ("Google Cloud desktop" if obj["cloud"] == "GoogleCloud" else
                "Azure Virtual Desktop")
    evidence = [f"# {platform} evidence summary", "", *common,
                "This is an inventory of review statements, not raw evidence or a compliance result.",
                "Unlisted checks are **not verified**, never treated as met.", "",
                "| Check | Result | Source type |", "|---|---|---|"]
    ssp = ["# System Security Plan starter — incomplete", "", *common,
           "This is a drafting aid, not a completed SSP, control attestation, or authorization.",
           "An operator must define the system boundary, responsibilities and scope.", "",
           "## Sections the system owner must complete",
           "- System owner, business purpose and approved data types.",
           "- Boundary, network and data-flow diagrams; inherited services and responsibilities.",
           "- User, administrator and third-party access; device and session restrictions.",
           "- Approved file storage, data retention, backup, incident response and recovery.",
           "- Applicable control baseline; per-control implementation, evidence and remaining actions.",
           "", "## Observations to reconcile with the system boundary"]
    for key, (label, _, next_step) in cloud_signals(obj["cloud"]).items():
        obs = by_signal.get(key, {"result": "unverified"})
        status = RESULTS[obs["result"]]
        source = SOURCES[obs["source"]] if "source" in obs else "—"
        evidence.append(f"| {label} | {status} | {source} |")
        ssp.append(f"- **{status}:** {label}. {next_step}")
    evidence.extend(["", "Keep supporting artifacts in an approved, restricted repository.",
                     "Do not attach secrets, identities, tenant details or customer data here."])
    ssp.extend(["", "Document scope and exceptions, then obtain review from the responsible assessor or authorizing party."])
    return {
        "evidence.md": "\n".join(evidence) + "\n",
        "ssp-starter.md": "\n".join(ssp) + "\n",
    }


def write_packet(out, files):
    # Create exclusively; no existing output directory or files are overwritten.
    out.mkdir(mode=0o700)
    written = []
    try:
        for name, content in files.items():
            target = out / name
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            written.append(target)
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
                file.write(content)
    except OSError:
        for target in written:
            try:
                target.unlink()
            except OSError:
                pass
        try:
            out.rmdir()
        except OSError:
            pass
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True,
                        help="new output directory under an existing private parent")
    args = parser.parse_args(argv)
    try:
        obj, observations = read_manifest(args.manifest)
        write_packet(args.out, render(obj, observations))
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        # Do not echo user-supplied paths or raw manifests.
        print(f"error: could not read or write packet ({error.strerror})", file=sys.stderr)
        return 1
    print("Created evidence.md and ssp-starter.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
