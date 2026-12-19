# 사용: python patch_hanul_caps.py <서버>/config/cbvcore/progress.json
import json, sys, shutil, os
p = sys.argv[1]; shutil.copy(p, p + ".bak-hanulcaps")
d = json.load(open(p, encoding="utf-8"))
add = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanul_caps.json"), encoding="utf-8"))
d["regions"].setdefault("hanul", {}).update(add)
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("hanul caps =", d["regions"]["hanul"]["caps"])
