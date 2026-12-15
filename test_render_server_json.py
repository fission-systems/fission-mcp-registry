import tempfile
import unittest
from pathlib import Path

import render_server_json as r


class ServerJsonTests(unittest.TestCase):
    def test_entry_points_at_the_release_asset_with_its_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp, r.ASSET)
            bundle.write_bytes(b"bundle")
            entry = r.server_json("v1.2.3", bundle, "o/r")
            digest = r.sha256(bundle)
        self.assertEqual(entry["name"], "io.github.fission-systems/fission")
        self.assertEqual(entry["version"], "1.2.3")
        (package,) = entry["packages"]
        self.assertEqual(package["registryType"], "mcpb")
        self.assertEqual(package["identifier"],
                         f"https://github.com/o/r/releases/download/v1.2.3/{r.ASSET}")
        self.assertEqual(package["version"], "1.2.3")
        self.assertEqual(package["fileSha256"], digest)
        self.assertEqual(package["transport"], {"type": "stdio"})

    def test_description_fits_the_registry_limit(self):
        self.assertLessEqual(len(r.DESCRIPTION), 100)

    def test_the_asset_name_contains_mcp(self):
        # The registry requires "mcp" in an MCPB package URL.
        self.assertIn("mcp", r.ASSET)

    def test_only_final_release_tags_are_accepted(self):
        self.assertEqual(r.version_of("v1.2.0"), "1.2.0")
        for bad in ("1.2.0", "main", "v1.2", "v1.3.0-rc.1"):
            with self.assertRaises(SystemExit):
                r.version_of(bad)


if __name__ == "__main__":
    unittest.main()
