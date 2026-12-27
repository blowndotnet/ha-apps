"""Run with: python -m unittest discover scripts"""

import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import update_app
from jinja2.exceptions import SecurityError

SHA = "1234567" + "0" * 33
CONFIG = b"---\nname: App\nversion: dev\nslug: code-server\nschema:\n  name: str\n"
README = b'{% if channel == "edge" %}\nEDGE\n{% endif %}\n{{ repo }} {{ version }}\n'


def index(*platforms):
    entries = [dict(zip(("os", "architecture"), p.split("/"))) for p in platforms]
    return json.dumps({"manifests": [{"platform": e} for e in entries]}).encode()


class UpdateApp(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.pages = {
            "/commits/main": json.dumps({"sha": SHA}).encode(),
            "/releases/latest": json.dumps(
                {"tag_name": "v8.0.0", "body": "- Fix @me (#12)\r\n"}
            ).encode(),
            "ghcr.io/token": b'{"token": "t"}',
            "/manifests/": index("linux/amd64", "linux/arm64", "unknown/unknown"),
            "/config.yaml": CONFIG,
            "/.README.j2": README,
            "/DOCS.md": b"docs\n",
            "/icon.png": b"\x89icon",
            "/logo.png": b"\x89logo",
        }
        self.urls = []
        for patch in (
            mock.patch.object(update_app, "ROOT", self.root),
            mock.patch.object(update_app, "fetch", self.fetch),
            mock.patch.dict("os.environ", {"GITHUB_OUTPUT": ""}),
            mock.patch("builtins.print"),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def fetch(self, url, _headers=None):
        self.urls.append(url)
        page = next(page for part, page in self.pages.items() if part in url)
        if isinstance(page, int):
            raise urllib.error.HTTPError(url, page, "", {}, None)
        return page

    def read(self, path):
        return (self.root / path).read_bytes().decode()

    def test_edge(self):
        update_app.main("code-server-edge")
        config = self.read("code-server-edge/config.yaml")
        self.assertIn('version: "1234567"\nimage: ghcr.io/blowndotnet/', config)
        self.assertIn("slug: code-server-edge\nstage: experimental\n", config)
        self.assertIn("  name: str\n", config)
        self.assertIn("EDGE", self.read("code-server-edge/README.md"))
        self.assertTrue(any(f"/{SHA}/code-server/DOCS.md" in u for u in self.urls))

    def test_stable(self):
        update_app.main("code-server")
        config = self.read("code-server/config.yaml")
        self.assertIn('name: App\nversion: "8.0.0"\n', config)
        self.assertNotIn("stage:", config)
        self.assertNotIn("EDGE", self.read("code-server/README.md"))
        self.assertEqual(
            self.read("code-server/CHANGELOG.md"),
            "- Fix @me ([#12](https://github.com/blowndotnet/app-code-server/pull/12))\n",
        )
        self.assertTrue(any("/v8.0.0/code-server/DOCS.md" in u for u in self.urls))

    def test_template_cannot_run_code(self):
        template = b"{{ ''.__class__.__mro__[1].__subclasses__() }}"
        with mock.patch.dict(self.pages, {"/.README.j2": template}):
            with self.assertRaises(SecurityError):
                update_app.main("code-server")
        self.assertFalse((self.root / "code-server").exists())

    def test_nothing_to_publish(self):
        for part in ("/releases/latest", "/manifests/"):
            with self.subTest(part), mock.patch.dict(self.pages, {part: None}):
                update_app.main("code-server")
                self.assertFalse((self.root / "code-server").exists())

    def test_failures_leave_the_folder_alone(self):
        (self.root / "code-server").mkdir()
        (self.root / "code-server/config.yaml").write_text("old")
        for part, page in {
            "ghcr.io/token": 403,
            "/manifests/": index("linux/amd64"),
            "/DOCS.md": None,
            "/config.yaml": b"name: App\n",
        }.items():
            with self.subTest(part), mock.patch.dict(self.pages, {part: page}):
                with self.assertRaises(SystemExit):
                    update_app.main("code-server")
                self.assertEqual(self.read("code-server/config.yaml"), "old")


if __name__ == "__main__":
    unittest.main()
