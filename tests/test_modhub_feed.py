import json
import tempfile
import unittest
from pathlib import Path

import modhub_feed


class ParseModsTests(unittest.TestCase):
    def test_parses_names_filters_placeholders_and_keeps_first_duplicate(self):
        pages = [
            """
            <h4>  O&#39;Brien &amp; Sons <em>Pack</em> </h4>
            <a href="?mod_id=123">Download</a>
            <h4>FEATURED Mod</h4><a href="?mod_id=999">Download</a>
            <h4>   </h4><a href="?mod_id=888">Download</a>
            """,
            """
            <h4>Renamed version</h4><a href="?mod_id=123">Download</a>
            <h4>Second Mod</h4><a href="?mod_id=456">Download</a>
            """,
        ]

        self.assertEqual(
            {"123": "O'Brien & Sons Pack", "456": "Second Mod"},
            modhub_feed.parse_mods(pages),
        )


class UpdateFeedTests(unittest.TestCase):
    def test_empty_results_leave_existing_files_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "state.json"
            feed_path = Path(directory) / "feed.xml"
            state_path.write_text('{"seen":["123"],"items":[]}')
            feed_path.write_text("existing feed")

            with self.assertRaisesRegex(SystemExit, "Keine Mods gefunden"):
                modhub_feed.update_feed(
                    ["<html>unexpected page structure</html>"], state_path, feed_path
                )

            self.assertEqual('{"seen":["123"],"items":[]}', state_path.read_text())
            self.assertEqual("existing feed", feed_path.read_text())

    def test_tracks_seen_mods_and_prepends_only_new_items(self):
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "state.json"
            feed_path = Path(directory) / "feed.xml"
            state_path.write_text(json.dumps({
                "seen": ["123"],
                "items": [{"id": "123", "name": "Old Mod", "date": "yesterday"}],
            }))
            pages = [
                '<h4>New &amp; Improved</h4><a href="?mod_id=456">Download</a>'
                '<h4>Old Mod</h4><a href="?mod_id=123">Download</a>'
            ]

            self.assertEqual(
                (2, 1),
                modhub_feed.update_feed(pages, state_path, feed_path, now="today"),
            )

            state = json.loads(state_path.read_text())
            self.assertEqual(["456", "123"], state["seen"])
            self.assertEqual(
                [
                    {"id": "456", "name": "New & Improved", "date": "today"},
                    {"id": "123", "name": "Old Mod", "date": "yesterday"},
                ],
                state["items"],
            )
            self.assertIn("<title>New &amp; Improved</title>", feed_path.read_text())


if __name__ == "__main__":
    unittest.main()
