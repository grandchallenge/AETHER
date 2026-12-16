"""Read-only bounded access to the common pinned source preflight packet."""
import hashlib
import json
from pathlib import Path

MANIFEST = Path(__file__).with_name("trial-source-manifest.json")
MAX_CHARS = 2400

class SourcePacket:
    def __init__(self, directory):
        self.directory=Path(directory)
        self.entries={}
        for entry in json.loads(MANIFEST.read_text())["entries"]:
            name=entry["name"]
            if Path(name).name!=name or name in self.entries:
                raise ValueError("invalid manifest name")
            self.entries[name]=entry
        for name in self.entries:self._read(name)

    def _read(self,name):
        if name not in self.entries:
            raise ValueError("not an admitted source object")
        e=self.entries[name]
        p=self.directory/name
        if p.is_symlink() or not p.is_file():
            raise ValueError("source not a regular object")
        with p.open("rb") as f: b=f.read(e["bytes"]+1)
        if len(b)!=e["bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]:
            raise ValueError("source identity mismatch")
        return b.decode("utf-8")

    def index(self):
        return [{"name":n,"bytes":e["bytes"],"sha256":e["sha256"]} for n,e in self.entries.items()]

    def read(self,name,offset=0,chars=MAX_CHARS):
        if type(offset)!=int or type(chars)!=int or not 0<=offset or not 1<=chars<=MAX_CHARS:
            raise ValueError("invalid range")
        text=self._read(name)
        if offset>len(text):
            raise ValueError("offset past end")
        end=min(offset+chars,len(text))
        return {"name":name,"sha256":self.entries[name]["sha256"],"offset":offset,
                "next_offset":end if end<len(text) else None,"text":text[offset:end]}

    def search(self,query,limit=8):
        if not isinstance(query,str) or not 2<=len(query)<=120 or type(limit)!=int or not 1<=limit<=8:
            raise ValueError("invalid search")
        found=[]
        for name in self.entries:
            text=self._read(name)
            for start in range(0,len(text),MAX_CHARS):
                chunk=text[start:start+MAX_CHARS]
                if query.casefold() in chunk.casefold():
                    found.append({"name":name,"offset":start,"preview":chunk[:240]})
                    if len(found)==limit:return found
        return found
