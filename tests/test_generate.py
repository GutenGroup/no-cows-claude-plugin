"""Offline tests for scripts/generate.py. Run: python3 -m unittest discover -s tests -v
The live-kit check is separate: python3 scripts/generate.py --source https://no-cows.com/mcp-kit --check"""
import copy
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import generate  # noqa: E402

SERVER = "https://no-cows.com/mcp"


def catalog_from(doc, extra=()):
    """A catalog with exactly the tools the checked-in map names (plus any extra tool dicts)."""
    read_only = set(doc["read_only"]["tools"])
    tools = [{"name": n, "area": "x", "access": "read" if n in read_only else "write", "twoPhase": False,
              "description": "Does a thing.", "annotations": {"readOnlyHint": n in read_only}}
             for n, _, _ in generate.group_tools(doc)]
    tools += list(extra)
    return {"catalogHash": "testhash0000", "server": SERVER, "toolCount": len(tools), "tools": tools}


class GroupMap(unittest.TestCase):
    def setUp(self):
        self.doc = generate.load_groups()
        self.cat = catalog_from(self.doc)

    def fails(self, cat, doc, *words):
        with self.assertRaises(SystemExit) as cm:
            generate.render_section(cat, doc)
        for w in words:
            self.assertIn(w, str(cm.exception))

    def test_current_map_is_complete(self):
        generate.render_section(self.cat, self.doc)

    def test_tool_without_a_group_fails(self):
        new = {"name": "brand_new_tool", "description": "Posts something.", "annotations": {"readOnlyHint": False}}
        self.fails(catalog_from(self.doc, [new]), self.doc, "no group", "brand_new_tool")

    def test_map_naming_a_missing_tool_fails(self):
        cat = copy.deepcopy(self.cat)
        cat["tools"] = [t for t in cat["tools"] if t["name"] != "grant_bot"]
        self.fails(cat, self.doc, "does not have", "grant_bot")

    def test_tool_in_two_groups_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["read_only"]["tools"].append("grant_bot")
        self.fails(self.cat, doc, "two groups", "grant_bot")

    def test_read_only_group_must_be_read_only_in_catalog(self):
        cat = copy.deepcopy(self.cat)
        name = self.doc["read_only"]["tools"][0]
        next(t for t in cat["tools"] if t["name"] == name)["annotations"]["readOnlyHint"] = False
        self.fails(cat, self.doc, "read-only", name)

    def test_owner_key_tool_needs_the_note(self):
        cat = copy.deepcopy(self.cat)
        next(t for t in cat["tools"] if t["name"] == "grant_bot")["description"] = "Lend a bot. Only from a key a workspace owner made."
        doc = copy.deepcopy(self.doc)
        for g in doc["groups"]:
            for item in g.get("items", []):
                if "grant_bot" in item["tools"]:
                    item["text"] = item["text"].replace("Owner-made key only.", "").strip()
        self.fails(cat, doc, "owner-made key", "grant_bot")
        generate.render_section(cat, self.doc)  # the real map carries the note

    def test_payment_wording_in_a_description_fails(self):
        cat = copy.deepcopy(self.cat)
        cat["tools"][0]["description"] = "Charge the customer's card."
        self.fails(cat, self.doc, "payments")


class Section(unittest.TestCase):
    def setUp(self):
        self.doc = generate.load_groups()
        self.section = generate.render_section(catalog_from(self.doc), self.doc)

    def test_names_the_groups_and_the_money_note(self):
        s = self.section
        self.assertTrue(s.startswith("## What this server's tools can do\n"))
        for words in ("Posts or publishes", "Runner-only tools", "Closes or deletes", "Changes access", "**Money**",
                      "Changes board state", "No tool on this server moves money or charges a card",
                      "Owner-made key only", "Every other tool on the server only reads."):
            self.assertIn(words, s)

    def test_every_non_read_tool_is_named(self):
        for name, gid, _ in generate.group_tools(self.doc):
            if gid != "read_only":
                self.assertIn("`" + name + "`", self.section, name)

    def test_checked_in_readmes_carry_the_generated_section(self):
        for rel in ("README.md", os.path.join("plugins", "no-cows", "README.md")):
            with open(os.path.join(ROOT, rel)) as f:
                self.assertIn(self.section, f.read(), rel)

    def test_checked_in_plugin_json_has_the_sentence_and_version(self):
        with open(os.path.join(ROOT, "plugins", "no-cows", ".claude-plugin", "plugin.json")) as f:
            plugin = json.load(f)
        self.assertTrue(plugin["version"].startswith(generate.BASE_VERSION + "+"))
        self.assertTrue(plugin["description"].endswith(self.doc["plugin_description_sentence"]))


if __name__ == "__main__":
    unittest.main()
