"""Exercise the wrapper with a fake Azure CLI; never call Azure."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

PLAN = Path(__file__).resolve().parents[1] / "bin" / "azure-plan"
SUB = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
TENANT = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
OTHER = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"

FAKE = """#!/bin/bash
echo "$*" >> "$CALL_LOG"
case "$1 $2" in
  "cloud show") echo "$FAKE_CLOUD" ;;
  "account show") echo "$FAKE_TENANT" ;;
  "group show") exit "$GROUP_EXIT" ;;
  "deployment group") [[ "$3" == what-if ]] || exit 99 ;;
  *) exit 98 ;;
esac
"""


class PlanTests(unittest.TestCase):
    def invoke(self, *, cloud="AzureCloud", tenant=TENANT, group="0", prefix="tcapilot"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            fake = path / "az"
            fake.write_text(FAKE)
            fake.chmod(0o755)
            log = path / "invocations"
            env = dict(os.environ)
            env.update(
                PATH=tmp + os.pathsep + env["PATH"],
                FAKE_CLOUD=cloud,
                FAKE_TENANT=tenant,
                GROUP_EXIT=group,
                CALL_LOG=str(log),
            )
            ret = subprocess.run(
                [PLAN, SUB, TENANT, "pilot-rg", prefix, "eastus2"],
                env=env, text=True, capture_output=True, check=False
            )
            return ret, log.read_text() if log.exists() else ""

    def test_only_what_if_with_explicit_subscription(self):
        ret, calls = self.invoke()
        self.assertEqual(ret.returncode, 0, ret.stderr)
        self.assertIn("deployment group what-if --subscription " + SUB, calls)
        self.assertIn("--parameters prefix=tcapilot location=eastus2", calls)
        self.assertNotIn("deployment group create", calls)

    def test_other_cloud_is_rejected(self):
        ret, calls = self.invoke(cloud="AzureUSGovernment")
        self.assertNotEqual(ret.returncode, 0)
        self.assertNotIn("account show", calls)
        self.assertNotIn("deployment", calls)

    def test_wrong_tenant_is_rejected(self):
        ret, calls = self.invoke(tenant=OTHER)
        self.assertNotEqual(ret.returncode, 0)
        self.assertNotIn("group show", calls)
        self.assertNotIn("deployment", calls)

    def test_unknown_group_is_not_created(self):
        ret, calls = self.invoke(group="4")
        self.assertNotEqual(ret.returncode, 0)
        self.assertIn("group show", calls)
        self.assertNotIn("deployment", calls)

    def test_bad_prefix_skips_cli(self):
        ret, calls = self.invoke(prefix="--location")
        self.assertEqual(ret.returncode, 2)
        self.assertEqual(calls, "")
