# 쓰는 법: python patch.py <config/cbvcore 폴더>
# quest.json 에 사이드 퀘스트(돌 속의 발자국, 전기 없이 켜진 간판)의 인물·대화·사건·규칙을 더하고,
# titles.json 에 초월 칭호를 더해요(같은 id 는 바꿔 넣음). 여러 번 돌려도 같아요.
import json, sys, os
here = os.path.dirname(os.path.abspath(__file__)); cfg = sys.argv[1]
qp = os.path.join(cfg, "quest.json"); tp = os.path.join(cfg, "titles.json")
q = json.load(open(qp, encoding="utf-8")); add = json.load(open(os.path.join(here, "quest_add.json"), encoding="utf-8"))
base = next(v for v in q["dialogues"].values() if "speakers" in v)
speakers = dict(base["speakers"]); speakers.update(add.get("speakers", {}))
for k, pages in add["dialogues"].items():
    for p in pages: assert p["speaker"] in speakers, p["speaker"]
    q["dialogues"][k] = {"escapeAction": base.get("escapeAction", "q.dialogue.close();"), "speakers": speakers, "pages": pages}
for k, v in add["on"].items(): q["on"][k] = v
for k, v in add.get("npcs", {}).items():
    if k not in q["npcs"]: q["npcs"][k] = dict(v, rules=[])
    else: assert q["npcs"][k]["tag"] == v["tag"], k
ids = {s["id"] for s in add.get("sides", [])}
q["sides"] = [s for s in q.get("sides", []) if s.get("id") not in ids] + add.get("sides", [])
mine = set(add["dialogues"])
for n in q["npcs"].values():
    if "rules" in n: n["rules"] = [x for x in n["rules"] if x.get("dialogue") not in mine]
ins = {}
for r in add["rules"]: ins.setdefault(r["npc"], []).append({"when": r["when"], "dialogue": r["dialogue"]})
for npc, rs in ins.items():
    cur = q["npcs"][npc].get("rules", [])
    lg = [x for x in cur if str(x.get("dialogue", "")).startswith("lgd_")]  # 히든 전설 단서는 앞에 둠 (받으면 저절로 빠짐)
    q["npcs"][npc]["rules"] = lg + rs + [x for x in cur if x not in lg]
json.dump(q, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = json.load(open(tp, encoding="utf-8")); new = json.load(open(os.path.join(here, "titles_add.json"), encoding="utf-8"))
tid = {x["id"] for x in new}
t["titles"] = [x for x in t["titles"] if x.get("id") not in tid] + new
json.dump(t, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("quest: 대화 %d, 사건 %d, 규칙 %d, 사이드 %d개(전체 %d), 인물 %d명 / titles: %d개" % (len(add["dialogues"]), len(add["on"]), len(add["rules"]), len(ids), len(q["sides"]), len(q["npcs"]), len(t["titles"])))
