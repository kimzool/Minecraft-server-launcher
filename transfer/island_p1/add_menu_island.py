# 서버 config/cbvcore/menu.json 에 "내 섬" 버튼을 넣어요. 사용: python add_menu_island.py <서버폴더>
import json, sys, os, shutil
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "config", "cbvcore", "menu.json")
m = json.load(open(p, encoding="utf-8"))
items = m.setdefault("items", [])
if any(i.get("action", {}).get("type") == "island" for i in items):
    print("이미 '내 섬' 버튼이 있어요"); sys.exit(0)
used = {i.get("slot") for i in items} | {22, 30, 31}  # 수첩·칭호·퀘스트 칸은 코드가 넣어요
rows = int(m.get("rows", 5))
free = [s for s in [29, 23, 33, 19, 25, 37, 43] + list(range(9, rows * 9)) if s not in used and s < rows * 9]
if not free: print("빈 칸이 없어요"); sys.exit(1)
L = lambda t, c="gray": json.dumps({"text": t, "color": c, "bold": False, "italic": False}, ensure_ascii=False)
items.append({"slot": free[0], "item": "minecraft:grass_block",
  "components": {"minecraft:custom_name": json.dumps({"text": "내 섬", "color": "green", "bold": True, "italic": False}, ensure_ascii=False),
                 "minecraft:lore": [L("농사짓고 꾸미는 나만의 섬"), L("배지 1개부터 받을 수 있어요"), L("돌아갈 땐 /섬 나가기", "yellow"), L(""), L("▶ 클릭해서 이동", "green")]},
  "action": {"type": "island"}})
shutil.copy(p, p + ".bak-island")
json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("'내 섬' 버튼을 칸", free[0], "에 넣었어요")
