"""Deterministic validation and packaging for original, human-reviewed word lists.

This module contains no production language data. Input order is an authored
priority, not a population frequency estimate. Standard library only.
"""
import argparse
import json
import pathlib
import re
import unicodedata

def token_valid(text, lang):
    if not isinstance(text,str) or not 1 <= len(text) <= 28:
        return False
    if lang == "en":
        return bool(re.fullmatch(r"[a-z]+(?:'[a-z]+)*",text))
    if lang == "ar":
        return all(unicodedata.category(c).startswith("L") and (
            0x621<=ord(c)<=0x63a or 0x641<=ord(c)<=0x64a or
            0x66e<=ord(c)<=0x6d3 or 0x6fa<=ord(c)<=0x6fc) for c in text)
    return False

def validate_pack(pack,lang):
    if pack.get("schema") != 1 or pack.get("language") != lang or lang not in ("en","ar"):
        raise ValueError("language/schema mismatch")
    sources=pack.get("sources")
    if not isinstance(sources,list) or not sources or not all(isinstance(s,str) and s.strip() for s in sources):
        raise ValueError("provenance missing")
    if pack.get("contexts") != {}:
        raise ValueError("supplemental pack must not contain contexts")
    words=pack.get("words")
    if not isinstance(words,list) or not 1<=len(words)<=50000:
        raise ValueError("word count")
    seen=set()
    for i,w in enumerate(words):
        if not isinstance(w,dict) or not token_valid(w.get("text"),lang):
            raise ValueError("invalid token")
        if w["text"] in seen or w.get("score") != len(words)-i:
            raise ValueError("duplicate or priority sequence")
        seen.add(w["text"])
    if len(json.dumps(pack,ensure_ascii=False).encode())>3000000:
        raise ValueError("pack exceeds size cap")

def build_pack(lang,source,provenance="Independent authored priority; not measured frequency"):
    words=[];seen=set()
    for line in source.splitlines():
        if line.strip().startswith("#"):continue
        for word in line.split():
            word=unicodedata.normalize("NFC",word).lower() if lang=="en" else unicodedata.normalize("NFC",word)
            if not token_valid(word,lang):raise ValueError(f"invalid {lang} token: {word!r}")
            if word not in seen:seen.add(word);words.append(word)
    pack={"schema":1,"language":lang,"sources":[provenance],"words":[{"text":w,"score":len(words)-i} for i,w in enumerate(words)],"contexts":{}}
    validate_pack(pack,lang)
    return pack

def write_pack(path,pack):
    pathlib.Path(path).write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--lang",required=True,choices=["ar","en"])
    parser.add_argument("--input",required=True,type=pathlib.Path)
    parser.add_argument("--output",required=True,type=pathlib.Path)
    parser.add_argument("--provenance",default="Independent authored priority; not measured frequency")
    args=parser.parse_args()
    pack=build_pack(args.lang,args.input.read_text(encoding="utf-8"),args.provenance)
    write_pack(args.output,pack)
    print(f"{args.lang}: {len(pack['words'])} unique words")
if __name__=="__main__":main()
