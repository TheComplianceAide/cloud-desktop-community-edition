#!/usr/bin/env python3
"""Read a narrow inventory from an existing pilot and emit an allowlisted manifest."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from render import read_manifest

UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def run(executable, *args, json_data=True):
    completed = subprocess.run(
        [executable, *args],
        check=True, text=True, capture_output=True, timeout=60,
    )
    return json.loads(completed.stdout) if json_data else completed.stdout.strip()


def check(value, pattern):
    if not re.fullmatch(pattern, value):
        raise ValueError("Invalid target identifier")


def azure(a):
    check(a.subscription, UUID)
    check(a.tenant, UUID)
    check(a.resource_group, r"[a-zA-Z0-9][a-zA-Z0-9_.()-]{0,89}(?<!\.)")
    check(a.prefix, r"[a-z][a-z0-9-]{1,13}[a-z0-9]")
    if run("az", "cloud", "show", "--query", "name", "-o", "tsv", json_data=False) != "AzureCloud":
        raise ValueError("AzureCloud commercial sign-in required")
    tenant = run("az", "account", "show", "--subscription", a.subscription,
                 "--query", "tenantId", "-o", "tsv", json_data=False)
    if tenant.lower() != a.tenant:
        raise ValueError("Tenant does not match")
    name = a.prefix + "-pool"
    scope = f"/subscriptions/{a.subscription}/resourceGroups/{a.resource_group}"
    pool = run("az", "resource", "show", "--subscription", a.subscription, "--ids",
               scope + "/providers/Microsoft.DesktopVirtualization/hostPools/" + name,
               "--query", "{name:name,type:type}", "-o", "json")
    if not isinstance(pool, dict) or str(pool.get("name")).lower() != name or str(pool.get("type")).lower() != "microsoft.desktopvirtualization/hostpools":
        raise ValueError("Azure host pool did not match the requested target")
    return "AzureCloud", [
        {"signal": "host-pool-present", "result": "seen", "source": "azure-resource-inventory"}
    ]


def gcp(a):
    check(a.project, r"[a-z][a-z0-9-]{4,28}[a-z0-9]")
    check(a.zone, r"[a-z][a-z0-9-]{2,29}-[a-z]")
    check(a.instance, r"[a-z](?:[-a-z0-9]{0,61}[a-z0-9])?")
    vm = run("gcloud", "compute", "instances", "describe", a.instance,
             "--project", a.project, "--zone", a.zone, "--format=json(name,networkInterfaces)", "--quiet")
    if not isinstance(vm, dict) or vm.get("name") != a.instance:
        raise ValueError("Google Cloud VM did not match the requested target")
    nics = vm.get("networkInterfaces")
    observed = [{"signal": "test-desktop-present", "result": "seen", "source": "gcp-asset-inventory"}]
    if isinstance(nics, list) and nics and all(isinstance(n, dict) and n.get("networkIP") and n.get("stackType") == "IPV4_ONLY" for n in nics):
        # Presence of any access config is treated conservatively as an external path.
        external = any(n.get("accessConfigs") or n.get("ipv6AccessConfigs") for n in nics)
        observed.append({"signal": "no-desktop-external-ip", "result": "not-seen" if external else "seen",
                         "source": "gcp-network-review"})
    return "GoogleCloud", observed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="provider", required=True)
    az = subs.add_parser("azure")
    for arg in ("subscription", "tenant", "resource-group", "prefix"):
        az.add_argument("--" + arg, required=True)
    gc = subs.add_parser("gcp")
    for arg in ("project", "zone", "instance"):
        gc.add_argument("--" + arg, required=True)
    for parser in (az, gc):
        parser.add_argument("--out", type=Path, required=True, help="New private manifest file")
    a = p.parse_args()
    created = False
    try:
        cloud, observations = (azure if a.provider == "azure" else gcp)(a)
        data = {
            "version": 1,
            "cloud": cloud,
            "asOf": datetime.now(timezone.utc).date().isoformat(),
            "kind": "inventory-snapshot",
            "observations": observations,
        }
        with os.fdopen(os.open(a.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as target:
            created = True
            json.dump(data, target, indent=2)
            target.write("\n")
        read_manifest(a.out)
    except (OSError, ValueError, subprocess.SubprocessError):
        if created:
            try:
                a.out.unlink()
            except OSError:
                pass
        print("Inventory collection failed; check the cloud, explicit target, read permissions, CLI, and unused output path.", file=sys.stderr)
        return 1
    print("Inventory manifest recorded. Review its narrow observations before using it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
