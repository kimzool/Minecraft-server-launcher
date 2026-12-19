# 쓰는 법: python patch.py <config/cbvcore 폴더>
# legend.json 에 히드런을, quest.json 에 뜨거운 돌·연구원 대화를, titles.json 에 칭호를 더해요. 여러 번 돌려도 같아요.
import json, sys, os, shutil, time
here = os.path.dirname(os.path.abspath(__file__)); cfg = sys.argv[1]
stamp = time.strftime("%Y%m%d-%H%M%S")
for f in ("legend.json", "quest.json", "titles.json"): shutil.copy(os.path.join(cfg, f), os.path.join(cfg, f + ".bak-heatran-" + stamp))
# legend
lp = os.path.join(cfg, "legend.json"); L = json.load(open(lp, encoding="utf-8")); new = json.load(open(os.path.join(here, "legend_add.json"), encoding="utf-8"))["legends"]
ids = {x["id"] for x in new}; L["legends"] = [x for x in L["legends"] if x["id"] not in ids] + new
json.dump(L, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# quest
qp = os.path.join(cfg, "quest.json"); q = json.load(open(qp, encoding="utf-8")); add = json.load(open(os.path.join(here, "quest_add.json"), encoding="utf-8"))
base = next(v for v in q["dialogues"].values() if "speakers" in v)
speakers = dict(base["speakers"]); speakers.update(add["speakers"])
for k, pages in add["dialogues"].items():
    for p in pages: assert p["speaker"] in speakers, p["speaker"]
    q["dialogues"][k] = {"escapeAction": base.get("escapeAction", "q.dialogue.close();"), "speakers": speakers, "pages": pages}
for k, v in add["on"].items(): q["on"][k] = v
for k, v in add["npcs"].items():
    if k not in q["npcs"]: q["npcs"][k] = dict(v, rules=[])
    else: assert q["npcs"][k]["tag"] == v["tag"], k
mine = set(add["dialogues"])
for n in q["npcs"].values():
    if "rules" in n: n["rules"] = [x for x in n["rules"] if x.get("dialogue") not in mine]
for r in reversed(add["rules"]):  # 히드런 규칙은 맨 앞 (용암의 칠색조 열쇠 대화보다 먼저, 한 번 듣고 나면 저절로 빠짐)
    q["npcs"][r["npc"]].setdefault("rules", []).insert(0, {"when": r["when"], "dialogue": r["dialogue"]})
json.dump(q, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# titles
tp = os.path.join(cfg, "titles.json"); t = json.load(open(tp, encoding="utf-8")); nt = json.load(open(os.path.join(here, "titles_add.json"), encoding="utf-8"))
tid = {x["id"] for x in nt}; t["titles"] = [x for x in t["titles"] if x.get("id") not in tid] + nt
json.dump(t, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("legend %d개, quest 대화 %d·규칙 %d·인물 %d, titles %d개" % (len(L["legends"]), len(add["dialogues"]), len(add["rules"]), len(q["npcs"]), len(t["titles"])))
print("yongam rules:", [r["dialogue"] for r in q["npcs"]["yongam"]["rules"]])
