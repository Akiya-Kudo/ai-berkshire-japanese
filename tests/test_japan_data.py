from __future__ import annotations

import argparse
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import japan_data  # noqa: E402


class JapanDataTest(unittest.TestCase):
    def test_missing_api_key_fails_without_network(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(SystemExit, "Missing EDINET_API_KEY"):
                japan_data.require_env("EDINET_API_KEY")

    def test_project_local_env_loads_without_overriding_shell_environment(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            env_file = Path(temp_dir) / ".env.local"
            env_file.write_text(
                "# local only\nEDINET_API_KEY=from-file\nJQUANTS_API_KEY='jquants-file'\n",
                encoding="utf-8",
            )
            with mock.patch.object(japan_data, "PROJECT_ENV_FILE", env_file):
                with mock.patch.dict(os.environ, {"EDINET_API_KEY": "from-shell"}, clear=True):
                    japan_data.load_project_env()
                    self.assertEqual(os.environ["EDINET_API_KEY"], "from-shell")
                    self.assertEqual(os.environ["JQUANTS_API_KEY"], "jquants-file")

    def test_edinet_list_filters_security_and_document_type(self) -> None:
        payload = {
            "results": [
                {"docID": "A", "secCode": "72030", "docTypeCode": "120"},
                {"docID": "B", "secCode": "72030", "docTypeCode": "130"},
                {"docID": "C", "secCode": "67580", "docTypeCode": "120"},
            ]
        }
        args = argparse.Namespace(date="2026-06-25", sec_code="7203", doc_type="120")
        stdout = io.StringIO()
        with mock.patch.dict(os.environ, {"EDINET_API_KEY": "test"}, clear=True):
            with mock.patch.object(japan_data, "request_bytes", return_value=json.dumps(payload).encode()):
                with redirect_stdout(stdout):
                    japan_data.edinet_list(args)
        self.assertEqual(json.loads(stdout.getvalue()), [payload["results"][0]])

    def test_edinet_download_uses_official_format_code(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "filing.pdf"
            args = argparse.Namespace(doc_id="S100TEST", format="pdf", output=str(output))
            with mock.patch.dict(os.environ, {"EDINET_API_KEY": "test"}, clear=True):
                with mock.patch.object(japan_data, "request_bytes", return_value=b"pdf") as request:
                    japan_data.edinet_download(args)
            self.assertEqual(output.read_bytes(), b"pdf")
            self.assertEqual(request.call_args.args[1]["type"], 2)

    def test_jquants_prices_passes_v2_parameters(self) -> None:
        frame = mock.Mock()
        frame.to_json.return_value = "[]"
        client = mock.Mock()
        client.get_eq_bars_daily.return_value = frame
        args = argparse.Namespace(code="72030", from_date="2026-01-01", to_date="2026-06-30")
        with mock.patch.object(japan_data, "jquants_client", return_value=client):
            with redirect_stdout(io.StringIO()):
                japan_data.jquants_prices(args)
        client.get_eq_bars_daily.assert_called_once_with(
            code="72030", from_yyyymmdd="20260101", to_yyyymmdd="20260630"
        )


if __name__ == "__main__":
    unittest.main()
