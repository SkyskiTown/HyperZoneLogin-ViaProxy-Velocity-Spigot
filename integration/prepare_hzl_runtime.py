#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fetch official pinned HZL runtime dependencies, checking the embedded upstream manifest.
Never publish or upload the downloaded jars. No unverified substitute repositories."""
import argparse
import base64
import concurrent.futures
import hashlib
import pathlib
import re
import urllib.parse
import urllib.request
import zipfile

HZL_SHA = "afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3"
CENTRAL = "https://repo.maven.apache.org/maven2/"
MANIFEST = "META-INF/hzl/runtime-dependencies.properties"

def sha256(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def read_manifest(jar):
    if sha256(jar) != HZL_SHA: raise ValueError("Pinned HZL SHA mismatch")
    with zipfile.ZipFile(jar) as z:
        lines=z.read(MANIFEST).decode("ascii").splitlines()
    fields={}
    for line in lines:
        if not line or line.startswith("#"): continue
        k,v=line.split("=",1)
        if k in fields: raise ValueError("duplicate dependency manifest field")
        fields[k]=v.replace("\\=","=")
    if fields.get("count") != "47": raise ValueError("unexpected dependency count")
    found=[]
    for i in range(47):
        prefix=f"dependency.{i}."
        g,a,v=(fields[prefix+k] for k in ("group","name","version"))
        if not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", x) and ".." not in x for x in (g,a,v)):
            raise ValueError("invalid manifest coordinate")
        raw=base64.b64decode(fields[prefix+"sha256"], validate=True)
        if len(raw)!=32: raise ValueError("invalid checksum")
        coord=f"{g}:{a}:{v}"
        file=(f"{g}-{a}-{v}.jar").lower().replace(":","-").replace(".","-")
        url=CENTRAL+g.replace(".","/")+f"/{a}/{v}/{a}-{v}.jar"
        found.append((coord,file,raw.hex(),url))
    if len(set(x[1] for x in found))!=len(found): raise ValueError("cache name collision")
    return found

def prepare(jar, destination):
    entries=read_manifest(jar)
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    def fetch(item):
        coord,file,expected,url=item
        output=destination/file
        for attempt in range(2):
            try:
                with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HZLVPS-isolated-test/0.0.7"}),timeout=35) as response:
                    final=urllib.parse.urlparse(response.geturl())
                    if final.scheme!="https" or final.hostname!="repo.maven.apache.org": raise ValueError("unapproved repository redirect")
                    data=response.read(100_000_001)
                if len(data)>100_000_000 or hashlib.sha256(data).hexdigest()!=expected:
                    raise ValueError("dependency size or checksum mismatch")
                with output.open("xb") as f: f.write(data)
                return f"PASS DEP {coord} SHA256={expected}"
            except (OSError, ValueError) as error:
                if attempt==1: return f"FAIL DEP {coord}: {type(error).__name__}"
        raise AssertionError("unreachable")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results=list(pool.map(fetch,entries))
    for r in results: print(r,flush=True)
    passed=sum(s.startswith("PASS") for s in results)
    print(f"HZL_DEPENDENCIES passed={passed} failed={len(entries)-passed}",flush=True)
    return 0 if passed==len(entries) else 1

def verify_cache(jar, directory):
    entries=read_manifest(jar)
    for coord,file,expected,_ in entries:
        p=directory/file
        if not p.is_file() or p.is_symlink() or sha256(p)!=expected:
            raise ValueError("unverified runtime dependency: "+coord)
    return entries

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--hzl",required=True,type=pathlib.Path);p.add_argument("--cache",required=True,type=pathlib.Path)
    a=p.parse_args();raise SystemExit(prepare(a.hzl.resolve(),a.cache.resolve()))
