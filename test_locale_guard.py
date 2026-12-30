import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from locale_guard import audit, main, pointer, read_catalog


class LocaleGuardTests(unittest.TestCase):
    def test_translated_and_reordered(self):
        self.assertEqual(audit({"msg": "Hello {name}, {count} items"}, {"msg": "{count} öğe, merhaba {name}"}), [])

    def test_missing_extra_nested_keys(self):
        findings = audit({"a": {"x": "Hi"}}, {"a": {"y": "Selam"}})
        self.assertEqual([(x["kind"], x["path"]) for x in findings], [("missing_key", "/a/x"), ("extra_key", "/a/y")])

    def test_placeholder_multiplicity_and_escapes(self):
        findings = audit({"x": "{name} {name} {{literal}}"}, {"x": "{name} {other} {{fake}}"})
        self.assertEqual(findings[0]["missing"], {"name": 1})
        self.assertEqual(findings[0]["extra"], {"other": 1})

    def test_type_and_array(self):
        self.assertEqual([x["kind"] for x in audit({"a": ["one", 1]}, {"a": ["bir", True, 3]})], ["array_length", "type_mismatch"])

    def test_blank_and_nontext(self):
        self.assertEqual([x["kind"] for x in audit({"a": "text", "b": 1}, {"a": " ", "b": 2})], ["empty_translation", "value_mismatch"])

    def test_optional_identical(self):
        self.assertEqual(audit({"a": "API"}, {"a": "API"}), [])
        self.assertEqual(audit({"a": "API"}, {"a": "API"}, warn_identical=True)[0]["kind"], "identical_text")

    def test_pointer(self):
        self.assertEqual(pointer(("a/b", "~c", 0)), "/a~1b/~0c/0")

    def test_duplicate_and_root(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "x.json"
            for bad in ('{"x":1,"x":2}', '[]'):
                file.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_catalog(file)

    def test_cli_json_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            ref, target = (Path(folder) / name for name in ("en.json", "tr.json"))
            ref.write_text('{"x":"hello {name}"}', encoding="utf-8")
            for content, code in [('{"x":"merhaba {name}"}', 0), ('{"x":"merhaba"}', 1), ('{', 2)]:
                target.write_text(content, encoding="utf-8")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(main([str(ref), str(target), "--format", "json"]), code)
                self.assertEqual(len(json.loads(out.getvalue())["reports"]), 1)


if __name__ == "__main__":
    unittest.main()
