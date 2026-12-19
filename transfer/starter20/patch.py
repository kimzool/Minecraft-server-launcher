# 사용: python patch.py <서버>/config/cbvcore/starter.json
# choose / choose_by_type 두 값만 넣고 나머지는 그대로 둬요. enabled 값을 출력해요.
import json, sys, shutil, os
p = sys.argv[1]
shutil.copy(p, p + ".bak-starter20")
d = json.load(open(p, encoding="utf-8"))
add = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "starter_add.json"), encoding="utf-8"))
d.update(add)
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("enabled =", d.get("enabled"), "/ choose =", d.get("choose"), "/ choose_by_type =", d.get("choose_by_type"))
