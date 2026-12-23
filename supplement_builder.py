"""Private-input-only merge of independent supplemental vocabulary.

No production data, network, or external dependencies. Never use public CI
to pass real pack inputs or outputs. Generic tests use synthetic fixtures.
"""
from copy import deepcopy
import unicodedata as ud
import json
import argparse
from pathlib import Path

NEW_SOURCE={"id":"hrlx-independent-supplement-v1","license":"HRLX-original-candidate","role":"independent-authored-vocabulary-not-frequency"}
NEW_PROVENANCE="hrlx-curated-independent-supplement-v1"

def norm(w,lang):
    if not isinstance(w,str):raise ValueError("not a word")
    w=ud.normalize("NFC",w).replace("’","'")
    if not 1<=len(w)<=28 or w.startswith("'") or w.endswith("'"):raise ValueError("invalid length/apostrophe")
    for c in w:
        n=ord(c)
        if c=="'" and lang!="ar":continue
        if not ud.category(c).startswith("L"):raise ValueError(f"invalid character: {w!r}")
        if lang=="ar":
            ok=0x621<=n<=0x63a or 0x641<=n<=0x64a or 0x66e<=n<=0x6d3 or 0x6fa<=n<=0x6fc
        else:
            ok=0x41<=n<=0x5a or 0x61<=n<=0x7a or 0xc0<=n<=0x24f or 0x1e00<=n<=0x1eff
        if not ok:raise ValueError("unexpected script")
    return w.lower()

def groups(source,lang):
    g=[]; pending=[]
    for line in source.splitlines():
        if line.strip().startswith("#"):
            if pending:g.append(pending);pending=[]
        else:
            for w in line.split():
                norm(w,lang);pending.append(w)
    if pending:g.append(pending)
    return g

def choose(curated,grouped,count,lang):
    seen={norm(w["text"],lang) for w in curated}; chosen=[]
    buckets=[iter(g) for g in grouped]
    while buckets and len(chosen)<count:
        next_buckets=[]
        for it in buckets:
            for w in it:
                k=norm(w,lang)
                if k not in seen:
                    seen.add(k);chosen.append(w);next_buckets.append(it);break
            if len(chosen)>=count:break
        buckets=next_buckets
    if len(chosen)!=count:raise ValueError(f"insufficient independent words: {len(chosen)}/{count}")
    return chosen

def replace_secondary(pack,source):
    out=deepcopy(pack);lang=pack["language"];n=pack["curatedWordCount"]
    if pack["schemaVersion"]!=2 or pack["provenance"]!="livekey-v5.2-curated-spacy-stopwords" or n<1 or n>=len(pack["words"]):
        raise ValueError("unexpected input schema")
    before=out["words"][:n]; old=out["words"][n:]
    # Reject ambiguous boundaries rather than remove curated data.
    scores={w["score"] for w in old}
    if len(scores)!=1 or next(iter(scores)) in {w["score"] for w in before}:
        raise ValueError("ambiguous supplement boundary")
    source_ids=[s["id"] for s in pack["sources"]]
    if source_ids.count("spacy-3.8.11-stopwords")!=1:raise ValueError("unexpected provenance")
    new=choose(before,groups(source,lang),len(old),lang)
    out["words"]=before+[{"text":w,"score":next(iter(scores))} for w in new]
    out["provenance"]=NEW_PROVENANCE
    out["sources"]=[s for s in pack["sources"] if s["id"]!="spacy-3.8.11-stopwords"]+[NEW_SOURCE]
    keys=[norm(w["text"],lang) for w in out["words"]]
    if len(set(keys))!=len(keys):raise ValueError("duplicate key")
    return out

def replace_primary(pack,independent):
    out=deepcopy(pack);lang=pack["language"]
    if lang not in ("ar","en") or pack["schema"]!=1:raise ValueError("unexpected primary")
    if len([s for s in pack["sources"] if "spaCy" in s])!=1:raise ValueError("unexpected provenance")
    kept=[w for w in pack["words"] if w["score"]>1]
    low=[w for w in pack["words"] if w["score"]==1]
    used={norm(t,lang) for k,v in pack["contexts"].items() for t in (k.split()+v)}
    if used.intersection(norm(w["text"],lang) for w in low):raise ValueError("low-priority token used by context")
    # Keep authored contexts and higher-priority rows byte-for-byte; replace the entire lower-priority tier.
    new=choose(kept,[independent],len(low),lang)
    out["words"]=kept+[{"text":w,"score":1} for w in new]
    out["sources"]=[s for s in pack["sources"] if "spaCy" not in s]+["HRLX independent authored supplemental tier v1; not measured frequency."]
    return out

def write(path,p):
    Path(path).write_text(json.dumps(p,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--base",required=True,type=Path);parser.add_argument("--input",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path);parser.add_argument("--primary",action="store_true")
    args=parser.parse_args();pack=json.loads(args.base.read_text(encoding="utf-8"))
    if args.primary:
        independent=[w["text"] for w in json.loads(args.input.read_text(encoding="utf-8"))["words"]]
        out=replace_primary(pack,independent)
    else:out=replace_secondary(pack,args.input.read_text(encoding="utf-8"))
    write(args.output,out)
if __name__=="__main__":main()
