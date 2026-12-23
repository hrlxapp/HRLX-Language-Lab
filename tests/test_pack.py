import json
import pathlib
import tempfile
import unittest
from pack_builder import build_pack, validate_pack, write_pack

class PackTests(unittest.TestCase):
    def test_english_deduplicates_and_orders_authored_input(self):
        pack = build_pack("en", "# topic\nGamma alpha Alpha beta can't\n")
        self.assertEqual([x["text"] for x in pack["words"]], ["gamma","alpha","beta","can't"])
        self.assertEqual([x["score"] for x in pack["words"]], [4,3,2,1])
        validate_pack(pack, "en")
    def test_arabic_accepts_arabic_only(self):
        pack = build_pack("ar", "# synthetic fixture\nمثال تجربة اختبار\n")
        validate_pack(pack,"ar")
        self.assertEqual(len(pack["words"]),3)
    def test_bad_tokens_rejected(self):
        for lang,text in [("en","word 123"),("ar","مثال abc"),("ar","مِثال"),("en","'word")]:
            with self.subTest(lang=lang,text=text),self.assertRaises(ValueError):
                build_pack(lang,text)
    def test_json_is_deterministic(self):
        pack=build_pack("en","alpha beta gamma")
        with tempfile.TemporaryDirectory() as d:
            a=pathlib.Path(d)/"a.json"; b=pathlib.Path(d)/"b.json"
            write_pack(a,pack);write_pack(b,pack)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertEqual(json.loads(a.read_text()),pack)
    def test_reject_duplicate_and_unordered_scores(self):
        p=build_pack("en","alpha beta")
        p["words"][1]["text"]="alpha"
        with self.assertRaises(ValueError):validate_pack(p,"en")
        p=build_pack("en","alpha beta")
        p["words"][1]["score"]=99
        with self.assertRaises(ValueError):validate_pack(p,"en")
    def test_missing_provenance(self):
        p=build_pack("en","alpha beta")
        p["sources"]=[]
        with self.assertRaises(ValueError):validate_pack(p,"en")

if __name__=="__main__":unittest.main()
