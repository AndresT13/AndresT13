import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import catalog


def repo(name, **props):
    return dict({"name": name, "owner": {"login": "AndresT13"}, "id": 0,
                 "private": False, "archived": False}, **props)


class CatalogTests(unittest.TestCase):
    def test_visibility(self):
        for hidden in (repo("secret", private=True), repo("foreign", owner={"login": "other"})):
            with self.assertRaises(ValueError):
                catalog.classify([hidden])

    def test_classification(self):
        groups = catalog.classify([repo("demo-spring-ai"), repo("batch", topics=["spring-batch"]),
                                   repo("old", archived=True), repo("renamed", id=catalog.FOLDERS["Unity"][0]),
                                   repo("generic"), repo("server", language="Java")])
        for key, name in [("Spring-AI", "demo-spring-ai"), ("Spring-Batch", "batch"),
                          ("Archived", "old"), ("Unity", "renamed"), ("Other", "generic"), ("Java", "server")]:
            self.assertIn(name, groups[key])
        with self.assertRaises(ValueError):
            catalog.classify([repo("../bad")])

    def test_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = root / "README.md"
            profile.write_text("intro\n## Project directory\n<!-- directory:start --><!-- directory:end -->end")
            rows = [repo("web", topics=["angular"]), repo("internal", private=True)]
            catalog.build(rows, root)
            first = profile.read_text()
            catalog.build(rows, root)
            self.assertEqual(first, profile.read_text())
            self.assertTrue(first.startswith("intro"))
            self.assertTrue(first.endswith("end"))
            self.assertIn("/web)", (root / "Repositories/Angular/README.md").read_text())
            self.assertTrue(all("internal" not in p.read_text() for p in root.rglob("*.md")))
            catalog.build([repo("other")], root)
            self.assertNotIn("/web)", (root / "Repositories/Angular/README.md").read_text())

    @patch("catalog.urlopen")
    def test_pages(self, fetch):
        fetch.side_effect = [io.BytesIO(b"[" + b"0," * 99 + b"0]"), io.BytesIO(b"[1]")]
        self.assertEqual(len(catalog.fetch()), 101)
