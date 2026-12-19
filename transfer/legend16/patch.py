# 쓰는 법: python patch.py <config/cbvcore 폴더>
# quest.json 에 히든 전설 단서 대화·사건·인물 규칙을 덧붙이고, titles.json 에 초월 칭호 2개를 더해요. 여러 번 돌려도 같아요.
import json, sys, os
here = os.path.dirname(os.path.abspath(__file__)); cfg = sys.argv[1]
qp = os.path.join(cfg, "quest.json"); tp = os.path.join(cfg, "titles.json")
q = json.load(open(qp, encoding="utf-8")); add = json.load(open(os.path.join(here, "quest_add.json"), encoding="utf-8"))
base = next(v for v in q["dialogues"].values() if "speakers" in v)
for k, pages in add["dialogues"].items():
    for p in pages: assert p["speaker"] in base["speakers"], p["speaker"]
    q["dialogues"][k] = {"escapeAction": base.get("escapeAction", "q.dialogue.close();"), "speakers": base["speakers"], "pages": pages}
for k, v in add["on"].items(): q["on"][k] = v
for r in add["rules"]:
    n = q["npcs"][r["npc"]]
    rules = [x for x in n.get("rules", []) if x.get("dialogue") != r["dialogue"]]
    n["rules"] = rules
ins = {}
for r in add["rules"]: ins.setdefault(r["npc"], []).append({"when": r["when"], "dialogue": r["dialogue"]})
for npc, rs in ins.items(): q["npcs"][npc]["rules"] = rs + q["npcs"][npc]["rules"]
json.dump(q, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = json.load(open(tp, encoding="utf-8")); new = json.load(open(os.path.join(here, "titles_add.json"), encoding="utf-8"))
ids = {x["id"] for x in new}
t["titles"] = [x for x in t["titles"] if x.get("id") not in ids] + new
json.dump(t, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("quest: 대화 %d, 사건 %d, 규칙 %d / titles: %d개" % (len(add["dialogues"]), len(add["on"]), len(add["rules"]), len(t["titles"])))
