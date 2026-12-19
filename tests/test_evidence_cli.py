import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / "evidence" / "render.py"


class RendererTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.temp = Path(self.tmp.name)
        self.dest = self.temp / "packet"
        self.azure = json.loads((ROOT / "evidence" / "example.json").read_text())

    def cli(self, source):
        return subprocess.run([sys.executable, str(RENDER), str(source), "--out",
                               str(self.dest)], capture_output=True, text=True)

    def run_payload(self, payload):
        path = self.temp / "input.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return self.cli(path)

    def test_azure_fixture_has_review_states_and_nonattestation(self):
        self.assertEqual(self.cli(ROOT / "evidence" / "example.json").returncode, 0)
        report = (self.dest / "evidence.md").read_text()
        ssp = (self.dest / "ssp-starter.md").read_text()
        self.assertIn("Azure Virtual Desktop evidence summary", report)
        self.assertIn("Synthetic example", report)
        self.assertIn("Observed | Azure resource inventory", report)
        self.assertIn("Checked; not observed | Azure Monitor ingestion test", report)
        self.assertIn("Not verified", report)
        self.assertIn("not a completed SSP", ssp)

    def test_gcp_fixture_uses_distinct_profile(self):
        self.assertEqual(self.cli(ROOT / "evidence" / "example-gcp.json").returncode, 0)
        report = (self.dest / "evidence.md").read_text()
        self.assertIn("Google Cloud desktop evidence summary", report)
        self.assertIn("Google Cloud Logging", report)
        self.assertNotIn("Azure", report)

    def test_empty_operator_manifest_reports_unverified(self):
        self.azure.update(kind="operator-review", observations=[])
        self.assertEqual(self.run_payload(self.azure).returncode, 0)
        report = (self.dest / "evidence.md").read_text()
        self.assertIn("Operator-entered", report)
        self.assertEqual(report.count("| Not verified |"), 7)

    def test_rejects_free_form_data_without_echoing_it(self):
        self.azure["observations"][0]["note"] = "confidential-free-form-value"
        result = self.run_payload(self.azure)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("confidential-free-form-value", result.stderr)
        self.assertFalse(self.dest.exists())

    def test_cross_cloud_and_mismatched_sources_rejected(self):
        self.azure["cloud"] = "GoogleCloud"
        self.assertEqual(self.run_payload(self.azure).returncode, 2)
        self.azure["cloud"] = "AzureCloud"
        self.azure["observations"][0]["source"] = "restore-drill"
        self.assertEqual(self.run_payload(self.azure).returncode, 2)

    def test_duplicate_key_and_duplicate_signal(self):
        path = self.temp / "input.json"
        path.write_text('{"version":1,"version":1}')
        self.assertIn("duplicate JSON key", self.cli(path).stderr)
        self.azure["observations"].append(self.azure["observations"][0])
        self.assertIn("only once", self.run_payload(self.azure).stderr)

    def test_rejects_invalid_date_boolean_version_and_large_file(self):
        self.azure["asOf"] = "2026-02-30"
        self.assertEqual(self.run_payload(self.azure).returncode, 2)
        self.azure.update(asOf="2026-03-01", version=True)
        self.assertEqual(self.run_payload(self.azure).returncode, 2)
        path = self.temp / "input.json"
        path.write_bytes(b" " * (64 * 1024 + 1))
        self.assertIn("64 KiB", self.cli(path).stderr)
        self.assertFalse(self.dest.exists())

    def test_no_overwrite(self):
        self.dest.mkdir()
        report = self.dest / "evidence.md"
        report.write_text("retain exactly")
        self.assertNotEqual(self.run_payload(self.azure).returncode, 0)
        self.assertEqual(report.read_text(), "retain exactly")
        self.assertFalse((self.dest / "ssp-starter.md").exists())

    @unittest.skipUnless(os.name == "posix", "mode bits are POSIX only")
    def test_outputs_not_accessible_to_group_or_others(self):
        self.assertEqual(self.run_payload(self.azure).returncode, 0)
        for path in (self.dest, *self.dest.iterdir()):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0)
