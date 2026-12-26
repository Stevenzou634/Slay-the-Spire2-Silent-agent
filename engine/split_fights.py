"""Split the collected fights into practice (two thirds) and exam (one third), always the same way.
Usage: python split_fights.py OUT_FOLDER FIGHTS_FILE...
"""
import json
import sys
import zlib
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1])
fights = [json.loads(line) for name in sys.argv[2:] for line in open(name, encoding="utf-8")]
fights.sort(key=lambda f: zlib.crc32(("order" + f["from_seed"]).encode()))    # mixed, so the first 30 are a fair sample
out.mkdir(parents=True, exist_ok=True)
for name, chosen in (("practice", [f for f in fights if zlib.crc32(f["from_seed"].encode()) % 3]),
                     ("exam", [f for f in fights if not zlib.crc32(f["from_seed"].encode()) % 3])):
    (out / f"{name}.jsonl").write_text("".join(json.dumps(f) + "\n" for f in chosen), encoding="utf-8")
    print(name, len(chosen), "AlphaDefect won", sum(f["alpha_won_in_run"] for f in chosen), dict(Counter(f["encounter"] for f in chosen)))
