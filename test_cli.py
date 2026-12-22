import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("probe_header_check.py")


class ProbeCLI(unittest.TestCase):
    def run_cli(self, content, *args):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "golden.csv"
            path.write_bytes(content)
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(path), *args],
                capture_output=True, text=True, timeout=10,
            )

    def test_differential_probe_is_one_label(self):
        r = self.run_cli(b'time_s,"v(in,out)"\n0,1\n', "--probe", "v(in,out)")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["actual"], ["time_s", "v(in,out)"])

    def test_naive_unquoted_split_rejected_as_mismatch(self):
        r = self.run_cli(b"time_s,v(in,out)\n", "--probe", "v(in,out)")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(json.loads(r.stdout)["missing"], ["v(in,out)"])

    def test_bom_crlf_and_two_probes(self):
        r = self.run_cli(b'\xef\xbb\xbftime_s,"v(in,out)",i(v1)\r\n',
                         "--probe", "v(in,out)", "--probe", "i(v1)")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_wrong_order_fails_without_missing_labels(self):
        r = self.run_cli(b'time_s,i(v1),"v(in,out)"\n', "--probe", "v(in,out)", "--probe", "i(v1)")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(json.loads(r.stdout)["missing"], [])

    def test_wrong_axis_fails(self):
        r = self.run_cli(b"freq_hz,v(out)\n", "--probe", "v(out)")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(self.run_cli(b"freq_hz,v(out)\n", "--axis", "freq_hz",
                                      "--probe", "v(out)").returncode, 0)

    def test_duplicate_label_rejected(self):
        self.assertEqual(self.run_cli(b"time_s,v(out),v(out)\n", "--probe", "v(out)").returncode, 2)

    def test_unclosed_quote_rejected(self):
        self.assertEqual(self.run_cli(b'time_s,"v(in,out)\n0,1\n', "--probe", "v(in,out)").returncode, 2)

    def test_header_size_bounded(self):
        self.assertEqual(self.run_cli(b"a" * 65_537, "--probe", "v(out)").returncode, 2)


if __name__ == "__main__":
    unittest.main()
