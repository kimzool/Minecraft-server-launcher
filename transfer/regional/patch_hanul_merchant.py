# 한울 merchant.json 을 1시간마다 옮기는 상인으로 바꿔요. 서버를 끈 뒤 config/cbvcore 폴더에서 실행: python patch_hanul_merchant.py
# 원본은 merchant.json.bak-1.8.3 으로 남겨요. 다른 값(자리·물건·가격)은 건드리지 않아요.
import json, shutil, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "merchant.json")
if not os.path.exists(f): f = "merchant.json"
shutil.copyfile(f, f + ".bak-1.8.3")
m = json.load(open(f, encoding="utf-8"))
m["mode"] = "rotate"
m["period_minutes"] = 60
m["rumor"] = True
m.setdefault("region", "hanul")
m["_설명_주기"] = "period_minutes: 몇 분마다 자리를 옮길지 (60 = 1시간). 0 이면 예전처럼 하루 한 번 rollover_hour 에. 하루 구매 한도(limit)는 그대로 하루 기준이에요. 지방별 상인은 merchant.<지방>.json (예: merchant.albia.json)."
json.dump(m, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("바꿈:", f, "mode=rotate period_minutes=60 rumor=true, 자리", len(m.get("spots", [])), "곳, enabled =", m.get("enabled"))
