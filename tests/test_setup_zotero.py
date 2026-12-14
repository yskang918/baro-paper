import importlib.util
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path

_p = Path(__file__).resolve().parents[1] / "skills" / "setup" / "scripts" / "setup.py"
_spec = importlib.util.spec_from_file_location("baro_setup", _p)
baro_setup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(baro_setup)


def no_mcp():
    return Path(tempfile.mkdtemp()) / "none.json"


class ZoteroStatusTest(unittest.TestCase):
    def test_zotero_status_variants(self):
        self.assertEqual(baro_setup.zotero_status(get=lambda url: 200, claude_json=no_mcp())["local_api"], "ok")
        self.assertEqual(baro_setup.zotero_status(get=lambda url: 403, claude_json=no_mcp())["local_api"], "disabled")

        def down(url):
            raise urllib.error.URLError("connection refused")
        self.assertEqual(baro_setup.zotero_status(get=down, claude_json=no_mcp())["local_api"], "not_running")

    def test_zotero_mcp_flag(self):
        cj = Path(tempfile.mkdtemp()) / ".claude.json"
        cj.write_text(json.dumps({"mcpServers": {"zotero": {"command": "zotero-mcp"}}}), encoding="utf-8")
        self.assertTrue(baro_setup.zotero_status(get=lambda url: 200, claude_json=cj)["mcp"])
        self.assertFalse(baro_setup.zotero_status(get=lambda url: 200, claude_json=no_mcp())["mcp"])


if __name__ == "__main__":
    unittest.main()
