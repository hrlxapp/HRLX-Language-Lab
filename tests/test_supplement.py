import unittest
from supplement_builder import replace_secondary, replace_primary
class Tests(unittest.TestCase):
    def secondary(self):
        return {"schemaVersion":2,"language":"fr","provenance":"livekey-v5.2-curated-spacy-stopwords","sources":[{"id":"livekey-original-v4-curated","license":"original","role":"curated-terms-and-n-grams"},{"id":"spacy-3.8.11-stopwords","license":"MIT","role":"supplementary-vocabulary-not-frequency"}],"curatedWordCount":2,"words":[{"text":"alpha","score":9},{"text":"beta","score":1},{"text":"omega","score":3},{"text":"sigma","score":3}],"bigrams":[{"a":"alpha","b":"beta","count":1}],"trigrams":[]}
    def test_exact_curated_boundary_and_context(self):
        x=self.secondary(); y=replace_secondary(x,"# A\nalpha gamma\n# B\ndelta epsilon")
        self.assertEqual(y["words"][:2],x["words"][:2]); self.assertEqual(y["bigrams"],x["bigrams"])
        self.assertEqual([w["text"] for w in y["words"][2:]],["gamma","delta"])
        self.assertEqual(len(y["words"]),len(x["words"]));self.assertNotIn("spacy",str(y).lower())
    def test_bad_boundary_rejected(self):
        x=self.secondary();x["words"][2]["score"]=9
        with self.assertRaises(ValueError):replace_secondary(x,"gamma delta")
    def test_bad_script_rejected(self):
        with self.assertRaises(ValueError):replace_secondary(self.secondary(),"gamma 123")
    def test_primary_preserves_context_and_replaces_lower_priority(self):
        x={"schema":1,"language":"en","sources":["original context","spaCy 3.8.11 stopwords (MIT; not frequencies)"],"words":[{"text":"alpha","score":11},{"text":"beta","score":12},{"text":"omega","score":1}],"contexts":{"alpha":["beta"]}}
        y=replace_primary(x,["gamma","delta"])
        self.assertEqual(y["words"][:2],x["words"][:2]);self.assertEqual(y["contexts"],x["contexts"])
        self.assertEqual(y["words"][2],{"text":"gamma","score":1});self.assertNotIn("spacy",str(y).lower())
    def test_primary_low_context_guard(self):
        x={"schema":1,"language":"en","sources":["original context","spaCy 3.8.11 stopwords (MIT; not frequencies)"],"words":[{"text":"alpha","score":11},{"text":"omega","score":1}],"contexts":{"alpha":["omega"]}}
        with self.assertRaises(ValueError):replace_primary(x,["gamma"])
    def test_insufficient_data_is_not_silently_substituted(self):
        with self.assertRaises(ValueError):replace_secondary(self.secondary(),"gamma")
if __name__=="__main__":unittest.main()
