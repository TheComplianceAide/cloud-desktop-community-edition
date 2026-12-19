"""Test provider invocations and output without authenticated tooling."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
SUB = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
TENANT = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"

FAKE = """#!/bin/bash
case "$1 $2 $3" in
  "cloud show --query") echo AzureCloud ;;
  "account show --subscription") echo "$FAKE_TENANT" ;;
  "resource show --subscription") echo '{"name":"tcapilot-pool","type":"Microsoft.DesktopVirtualization/hostPools"}' ;;
  "compute instances describe") printf '%s' "$FAKE_VM" ;;
  *) exit 96 ;;
esac
"""


class CollectorTests(unittest.TestCase):
    def run_collector(self, cloud, *, vm=None, tenant=TENANT, precreate=False):
        with tempfile.TemporaryDirectory() as directory:
            t = Path(directory)
            for name in ("az", "gcloud"):
                path = t / name
                path.write_text(FAKE)
                path.chmod(0o755)
            out = t / "inventory.json"
            if precreate:
                out.write_text("{}")
            env = dict(os.environ, PATH=directory + os.pathsep + os.environ["PATH"],
                       FAKE_VM=json.dumps(vm), FAKE_TENANT=tenant)
            args = (["azure", "--subscription", SUB, "--tenant", TENANT, "--resource-group", "pilot-rg", "--prefix", "tcapilot"]
                    if cloud == "azure" else ["gcp", "--project", "pilot-demo-123", "--zone", "us-central1-a", "--instance", "pilot-win"])
            result = subprocess.run([sys.executable, BASE / "evidence" / "collect.py", *args, "--out", out],
                                    env=env, capture_output=True, text=True, check=False)
            return result, json.loads(out.read_text()) if out.exists() else None

    def test_redacted_azure_snapshot(self):
        result, snapshot = self.run_collector("azure")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(snapshot["kind"], "inventory-snapshot")
        self.assertEqual(snapshot["observations"][0]["signal"], "host-pool-present")
        self.assertNotIn("tcapilot", json.dumps(snapshot))

    def test_wrong_tenant_writes_nothing(self):
        result, snapshot = self.run_collector("azure", tenant=SUB)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(snapshot)

    def test_no_overwrite(self):
        result, snapshot = self.run_collector("azure", precreate=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(snapshot, {})

    def test_gcp_config_and_unknown(self):
        for configs, stack, wanted in [
            ([], "IPV4_ONLY", "seen"), ([{"natIP": "203.0.113.45"}], "IPV4_ONLY", "not-seen"),
            ([], "IPV4_IPV6", None),
        ]:
            with self.subTest(wanted=wanted):
                result, snapshot = self.run_collector("gcp", vm={
                    "name": "pilot-win", "networkInterfaces": [
                        {"stackType": stack, "networkIP": "192.0.2.1", "accessConfigs": configs}
                    ]
                })
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("192.0.2.1", json.dumps(snapshot))
                self.assertNotIn("203.0.113.45", json.dumps(snapshot))
                if wanted:
                    self.assertEqual(snapshot["observations"][1]["result"], wanted)
                else:
                    self.assertEqual(len(snapshot["observations"]), 1)
