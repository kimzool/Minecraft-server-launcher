import json, sys
NAME = {"expression": "q.player.username", "type": "expression"}
def sp(name): return {"name": name}
def page(id, speaker, lines, nxt=None, inp=None):
    p = {"id": id, "speaker": speaker, "lines": lines}
    if inp is not None: p["input"] = inp
    elif nxt: p["input"] = "q.dialogue.set_page('%s');" % nxt
    return p
def ev(e, then="q.dialogue.close();"): return ["q.player.run_command('cbvq %s');" % e, then]
def expr(s): return {"type": "expression", "expression": s}
speakers = {"prof": sp("다솜 박사"), "saerom": sp("새롬"), "police": sp("솔숲 경찰관"), "naru": sp("레인저 나루"), "goyo": sp("고요단 단원"), "guide": sp("체육관 안내원"), "gate": sp("관리소 직원"), "maru": sp("마루"), "kid": sp("광장의 꼬마"), "daon": sp("게이트 직원 다온"), "eunha": sp("전망대 안내원 은하"), "scare": sp("허수아비 지기"), "grandpa": sp("약방 할아버지"), "farmer": sp("들녘 농부"), "toll": sp("요금소 직원"), "danbi": sp("야시장 상인 단비"), "hangyeol": sp("한결"), "police4": sp("네온 경찰관"), "keeper": sp("등대지기"), "keeper2": sp("곶 등대지기"), "ara": sp("아라"), "player": {"name": NAME}}
ESC = "q.dialogue.close();"

def intro(has):
    pages = [
        page("hello", "prof", [expr("'어서 와, ' + q.player.username + '! 한울지방에 온 걸 환영해.'"),
                               "나는 다솜이야. 이 새벽마을 연구소에서 포켓몬과 사람이 함께 걷는 길을 연구하고 있단다."], "road"),
        page("road", "prof", ["한울은 길로 이어진 땅이야. 마을과 마을이, 사람과 포켓몬이 길 위에서 만나지.",
                              "그래서 만든 게 여행 수첩이야. 네가 걸은 길을 수첩이 대신 기억해 줄 거야."], "ask"),
        page("ask", "prof", ["출발하기 전에 하나만 물어볼게. 여행에서 뭐가 제일 기대되니?"], inp={
            "type": "option", "vertical": True, "options": [
                {"text": "포켓몬을 만나는 것", "value": "pokemon", "action": ev("hope_pokemon", "q.dialogue.set_page('a_pokemon');")},
                {"text": "처음 보는 풍경", "value": "scenery", "action": ev("hope_scenery", "q.dialogue.set_page('a_scenery');")},
                {"text": "길에서 만날 사람들", "value": "people", "action": ev("hope_people", "q.dialogue.set_page('a_people');")}]}),
        page("a_pokemon", "prof", ["좋아하는 마음이 제일 큰 힘이지. 풀숲이 살랑이면 꼭 멈춰 서 보렴."], "partner"),
        page("a_scenery", "prof", ["그럼 눈을 크게 뜨고 다니렴. 한울에는 걸음을 멈추게 하는 풍경이 많단다."], "partner"),
        page("a_people", "prof", ["좋은 마음이야. 길 위에서 만난 사람은 오래 기억에 남거든."], "partner"),
    ]
    if has:
        pages += [page("partner", "prof", ["네 곁에는 벌써 든든한 길동무가 있구나.", "그 아이와 함께라면 어떤 길도 걱정 없겠어. 자, 여행 준비물을 챙겨 주마."], inp=ev("meet"))]
    else:
        pages += [page("partner", "prof", ["자, 이제 너와 함께 걸을 길동무를 만날 차례야.",
                                           "이 몬스터볼 안에서 어떤 아이가 너를 기다리고 있을지는 나도 몰라. 그래서 더 설레지 않니?"], "open"),
                  page("open", "prof", ["열어 보렴. 너희 둘의 첫 만남이야."], inp=ev("meet"))]
    return {"escapeAction": ESC, "speakers": speakers, "pages": pages}

dialogues = {
    "_설명": "코블몬 대화창 형식 그대로예요. 선택이나 끝맺음에서 q.player.run_command('cbvq 사건이름') 을 부르면 그 단계의 on.사건이름 동작이 실행돼요.",
    "pro_prof_intro": intro(False),
    "pro_prof_intro_has": intro(True),
    "pro_saerom_enter": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("in", "saerom", ["박사님! 저도 오늘 출발해요!", "어, 너도 오늘 길동무를 만났구나? 나는 새롬이야. 반가워!"], "dare"),
        page("dare", "saerom", ["나도 방금 내 길동무를 만났거든. 우리, 누가 더 호흡이 잘 맞는지 겨뤄 보지 않을래?", "준비되면 나한테 말을 걸어 줘!"], inp=ESC)]},
    "pro_saerom_battle": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("ask", "saerom", ["준비됐어? 져도 괜찮아. 처음은 누구나 서툴잖아."], inp={
            "type": "option", "vertical": True, "options": [
                {"text": "좋아, 해 보자!", "value": "yes", "action": ev("battle")},
                {"text": "잠깐만, 준비할게", "value": "no", "action": [ESC]}]})]},
    "pro_saerom_won": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("a", "saerom", ["우와, 졌다! 너희는 벌써 호흡이 잘 맞는구나."], "b"),
        page("b", "saerom", ["나도 더 강해질 거야. 길에서 다시 만나면 또 겨루자!", "아, 박사님이 너를 찾으시는 것 같아."], inp=ESC)]},
    "pro_saerom_lost": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("a", "saerom", ["이겼다! 그래도 너희, 처음인데 정말 잘 싸웠어."], "b"),
        page("b", "saerom", ["길에서 다시 만나면 또 겨루자. 그때는 서로 더 강해져 있겠지?", "아, 박사님이 너를 찾으시는 것 같아."], inp=ESC)]},
    "pro_saerom_idle": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("a", "saerom", ["나도 곧 출발할 거야. 길에서 만나면 꼭 아는 척해 줘!"], inp=ESC)]},
    "pro_prof_wait": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("a", "prof", ["새롬이가 너와 겨뤄 보고 싶어 하는구나. 첫 승부는 이기고 지는 것보다 함께 해 보는 게 중요하단다."], inp=ESC)]},
    "pro_prof_request": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("heal", "prof", ["둘 다 멋진 첫 승부였어. 자, 포켓몬들은 내가 쉬게 해 주마."], "ask"),
        page("ask", "prof", ["그리고 부탁이 하나 있단다. 이 여행 수첩 견본을 은솔숲 관리소의 나루에게 전해 주겠니?",
                             "1번 도로를 지나 솔숲시티 동쪽으로 나가면 은솔숲이 나온단다."], "rumor"),
        page("rumor", "prof", ["요즘 숲 쪽 길에서 표지판이 자꾸 사라진다는 이야기가 들려.", "가는 길에 이상한 점이 보이면 나루에게 알려 주렴."], "bye"),
        page("bye", "prof", [expr("'길은 걷는 사람이 있어야 이어진단다. 잘 다녀오렴, ' + q.player.username + '!'")], inp=ev("depart"))]},
    "prof_idle": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("a", "prof", ["길은 걷는 사람이 있어야 이어진단다. 수첩에 좋은 기록이 많이 쌓이길 바랄게."], inp=ESC)]},
    "prof_late_starter": {"escapeAction": ESC, "speakers": speakers, "pages": [
        page("a", "prof", ["어라, 아직 길동무가 없구나. 이 몬스터볼을 받으렴.", "어떤 아이가 너를 기다리고 있을지는 나도 모른단다."], inp=ev("late_meet"))]},
}

HOPE = {"texts": {
    "pokemon": "두근거리며 연 몬스터볼에서 {pokemon}이(가) 나왔다. 오늘부터 우리는 길동무다.",
    "scenery": "{pokemon}와(과) 함께 연구소 문을 나섰다. 처음 보는 풍경이 우리를 기다리고 있다.",
    "people": "다솜 박사님이 {pokemon}을(를) 소개해 주셨다. 이 길에서 또 누구를 만나게 될까."}}
GIFT = [{"do": "give", "item": "cobblemon:poke_ball", "count": 10, "when": {"not_tag": "cbv.h_prof"}},
        {"do": "give", "item": "cobblemon:potion", "count": 3, "when": {"not_tag": "cbv.h_prof"}},
        {"do": "tag", "add": "cbv.h_prof"}]
LAB = {"dim": "cbv:hanul", "pos": [179.5, 71, 1110.5]}
def dlg(*pages): return {"escapeAction": ESC, "speakers": speakers, "pages": list(pages)}
def opts(*o): return {"type": "option", "vertical": True, "options": [{"text": t, "value": v, "action": a} for (t, v, a) in o]}
def goto(pg): return ["q.dialogue.set_page('%s');" % pg]

dialogues.update({
    "c1_police": dlg(
        page("a", "police", ["아, 여행자구나! 마침 잘 왔다.", "혹시 오는 길에 2번 도로 표지판을 못 봤니?"], "b"),
        page("b", "police", ["밤사이에 표지판이 뽑혀서 사라졌단다. 길을 잃고 되돌아온 여행자가 벌써 셋이야."], inp=opts(
            ("누가 그런 걸까요?", "who", goto("who")),
            ("제가 찾아볼게요", "help", goto("ask")))),
        page("who", "police", ["그걸 모르겠단다. 표지판은 무겁기만 하고 팔 데도 없는데 말이야.", "그래서 더 이상한 일이지."], "ask"),
        page("ask", "police", ["은솔숲 관리소의 나루가 숲길을 살피고 있을 거야.", "동쪽 2번 도로 들머리에 관리소가 있으니, 가는 길에 이 이야기를 전해 주겠니?"], inp=ev("accept"))),
    "c1_police_wait": dlg(
        page("a", "police", ["관리소는 시티 동쪽이야. 나루에게 안부도 전해 주렴."], inp=ESC)),
    "c1_naru_meet": dlg(
        page("a", "naru", ["어서 오세요, 은솔숲 관리소예요. 저는 레인저 나루예요."], "b"),
        page("b", "naru", ["어, 그건 다솜 박사님의 여행 수첩 견본이네요! 기다리고 있었어요. 여기까지 가져다줘서 고마워요."], "c"),
        page("c", "naru", ["표지판 이야기도 들었군요. 네, 오늘 아침에도 두 개가 없어졌어요.", "뽑힌 자리 근처에서 회색 옷을 입은 사람들을 봤다는 여행자가 있었어요."], "d"),
        page("d", "naru", ["저는 관리소를 비울 수가 없어서요. 2번 도로 풀숲 쪽을 살펴봐 줄래요?", "위험해 보이면 바로 돌아와요. 약속이에요."], inp=ev("go"))),
    "c1_naru_wait": dlg(
        page("a", "naru", ["2번 도로는 관리소 동쪽으로 쭉 이어져요. 길에서 조금 벗어난 풀숲을 잘 살펴봐요."], inp=ESC)),
    "c1_goyo_a": dlg(
        page("a", "goyo", ["쉿. 조용히 해. 풀이 자라는 소리 안 들려?"], "b"),
        page("b", "goyo", ["표지판? 그런 게 서 있으니까 사람들이 몰려와서 숲이 시끄러워지는 거야."], inp=opts(
            ("표지판을 돌려주세요", "fight", goto("c")),
            ("(조용히 물러난다)", "leave", [ESC]))),
        page("c", "goyo", ["싫다면? 우리 고요단은 길을 지운다. 방해하지 마!"], inp=ev("fight_a"))),
    "c1_goyo_a_won": dlg(
        page("a", "goyo", ["졌다. 알았어, 표지판은 저쪽 풀숲에 있어. 가져가."], "b"),
        page("b", "goyo", ["하지만 기억해 둬. 길을 지우면 숲이 돌아와."], inp=ESC)),
    "c1_goyo_a_done": dlg(
        page("a", "goyo", ["표지판은 돌려줬잖아. 이제 좀 조용히 있게 해 줘."], inp=ESC)),
    "c1_goyo_b": dlg(
        page("a", "goyo", ["누구야? 아, 꼬마 여행자네."], "b"),
        page("b", "goyo", ["이 표지판? 주운 거야. 길 같은 건 없는 편이 숲한테 좋거든."], inp=opts(
            ("그건 모두의 표지판이에요", "fight", goto("c")),
            ("(조용히 물러난다)", "leave", [ESC]))),
        page("c", "goyo", ["모두의 것이라. 그럼 숲은 누구 거지? 말로는 안 되겠네!"], inp=ev("fight_b"))),
    "c1_goyo_b_won": dlg(
        page("a", "goyo", ["쳇, 꼬마인 줄 알고 얕봤네."], "b"),
        page("b", "goyo", ["표지판은 두고 갈게. 대장이 들으면 실망하겠지만."], inp=ESC)),
    "c1_goyo_b_done": dlg(
        page("a", "goyo", ["또 너야? 오늘은 그냥 풀 구경만 하는 거야. 정말이야."], inp=ESC)),
    "c1_goyo_lost": dlg(
        page("a", "goyo", ["거봐. 다치기 전에 조용히 돌아가."], inp=ESC)),
    "c1_goyo_idle": dlg(
        page("a", "goyo", ["조용히 좀 해 줄래? 풀이 자라는 소리를 듣는 중이야."], inp=ESC)),
    "c1_naru_return": dlg(
        page("a", "naru", ["표지판을 둘 다 찾았어요? 정말 고마워요! 이제 여행자들이 길을 잃지 않겠어요."], "b"),
        page("b", "naru", ["'길을 지우면 숲이 돌아온다.' 그 사람들이 정말 그렇게 말했어요?", "그 말, 어디선가 들어 본 것 같은데. 아니에요, 제가 더 알아볼게요."], "c"),
        page("c", "naru", ["표지판은 제가 다시 세울게요. 솔숲 버스 정류장 노선표에도 은솔숲 방면을 다시 붙여 둘 거예요."], "d"),
        page("d", "naru", ["이건 고마움의 표시예요. 숲을 지나면 돌담시티가 나와요.", "관장 석담 씨는 무뚝뚝해도 길을 아끼는 분이니, 꼭 도전해 봐요."], inp=ev("thanks"))),
    "c1_naru_gym": dlg(
        page("a", "naru", ["돌담시티는 은솔숲을 지나 동쪽 끝이에요. 숲에서는 표지판을 따라가요. 이제 제자리에 있으니까요."], inp=ESC)),
    "c1_guide": dlg(
        page("a", "guide", ["첫 배지를 땄군요, 축하해요! 아, 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'3번 도로 개울 다리가 물에 잠겼다더라. 길을 아끼는 여행자라면 가서 봐 주면 좋겠다.'", "관장님 말투 그대로예요."], "c"),
        page("c", "guide", ["3번 도로는 물보라시티로 가는 길이에요. 조심해서 다녀오세요."], inp=ev("heard"))),
})

RANGER = {"dim": "cbv:hanul", "pos": [277.5, 71, 797.5]}
C1_REWARD = [{"do": "money", "amount": 1000}, {"do": "give", "item": "cobblemon:super_potion", "count": 3}]
def grunt_talk(k): return [{"when": {"var": "c1_" + k, "is": "won"}, "dialogue": "c1_goyo_%s_done" % k}, {"dialogue": "c1_goyo_" + k}]
def grunt_on(k, other):
    return {
        "fight_" + k: [{"do": "battle", "tag": "cbv.q.goyo1" + k, "trainer": "goyo_c1_" + k, "win": "won_" + k, "lose": "lost_" + k, "delay": 10}],
        "won_" + k: [{"do": "set", "key": "c1_" + k, "value": "won"},
                     {"do": "dialogue", "id": "c1_goyo_%s_won" % k, "delay": 60},
                     {"do": "next", "when": {"var": "c1_" + other, "is": "won"}}],
        "lost_" + k: [{"do": "heal"}, {"do": "dialogue", "id": "c1_goyo_lost", "delay": 60}]}
g_on = {}
g_on.update(grunt_on("a", "b")); g_on.update(grunt_on("b", "a"))
CH1 = {
    "id": "c1", "name": "뽑힌 표지판", "need_badges": 0, "skip_badges": 2,
    "recap": ["솔숲시티에서 표지판이 사라졌다는 이야기를 듣고", "은솔숲 관리소의 나루에게 수첩 견본을 전했다.", "2번 도로에서 고요단 단원들과 겨뤄 표지판을 되찾고,", "돌담 체육관에서 첫 배지를 얻었다."],
    "skipped": C1_REWARD,
    "steps": [
        {"id": "to_solsup", "goal": "1번 도로를 지나 솔숲시티로 가 보자", "at": {"dim": "cbv:hanul", "pos": [192.5, 71, 865.5]},
         "auto": {"arrive": 45}, "on": {"arrive": [{"do": "sound", "id": "minecraft:block.note_block.bell", "volume": 0.6, "pitch": 1.2}, {"do": "next"}]}},
        {"id": "police", "goal": "솔숲 파출소가 소란스럽다. 경찰관에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [192.5, 71, 865.5]},
         "talk": {"police": "c1_police"}, "on": {"accept": [{"do": "next"}]}},
        {"id": "naru", "goal": "은솔숲 관리소의 나루를 찾아가자", "at": RANGER,
         "talk": {"naru": "c1_naru_meet", "police": "c1_police_wait"},
         "on": {"go": [{"do": "journal", "type": "story", "key": "c1_naru", "text": "은솔숲 관리소의 나루 씨에게 수첩 견본을 전했다. 표지판을 뽑아 가는 사람들이 있다고 한다."}, {"do": "next"}]}},
        {"id": "grunts", "goal": "2번 도로에서 표지판을 숨기는 두 사람을 찾아보자 (들머리 남쪽 풀숲, 가운데 북쪽 풀밭)", "at": {"dim": "cbv:hanul", "pos": [362.5, 71, 800.5]},
         "at_any": [{"pos": [321.5, 71, 807.5], "when": {"var": "c1_a", "not": "won"}}, {"pos": [402.5, 71, 790.5], "when": {"var": "c1_b", "not": "won"}}],
         "talk": {"goyo1a": grunt_talk("a"), "goyo1b": grunt_talk("b"), "naru": "c1_naru_wait"}, "on": g_on},
        {"id": "return", "goal": "되찾은 표지판을 나루에게 가져가자", "at": RANGER,
         "talk": {"naru": "c1_naru_return"},
         "on": {"thanks": C1_REWARD + [
             {"do": "journal", "type": "story", "key": "c1_signs", "text": "2번 도로에서 뽑힌 표지판을 되찾았다. 길은 누군가 돌봐야 길이었다."},
             {"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym", "goal": "은솔숲을 지나 돌담시티 체육관에 도전하자", "at": {"dim": "cbv:hanul", "pos": [604.5, 71, 797.5]},
         "auto": {"badges": 1}, "talk": {"naru": "c1_naru_gym"}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym", "goal": "돌담 체육관 안내원에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [604.5, 71, 797.5]},
         "talk": {"g1guide": "c1_guide"},
         "on": {"heard": [{"do": "journal", "type": "story", "key": "c1_end", "text": "돌담 체육관에서 첫 배지를 얻었다. 석담 관장님이 3번 도로의 개울 다리를 걱정하고 있었다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C1_NPCS = {
    "police": {"tag": "cbv.q.police"},
    "naru": {"tag": "cbv.q.naru"},
    "goyo1a": {"tag": "cbv.q.goyo1a", "idle": "c1_goyo_idle", "rules": [{"when": {"var": "c1_a", "is": "won"}, "dialogue": "c1_goyo_a_done"}]},
    "goyo1b": {"tag": "cbv.q.goyo1b", "idle": "c1_goyo_idle", "rules": [{"when": {"var": "c1_b", "is": "won"}, "dialogue": "c1_goyo_b_done"}]},
    "g1guide": {"tag": "cbv.q.g1guide"}
}

def narr(id, lines, nxt=None, inp=None):
    p = {"id": id, "lines": lines}
    if inp is not None: p["input"] = inp
    elif nxt: p["input"] = "q.dialogue.set_page('%s');" % nxt
    return p
def saerom2(first):
    return dlg(
        page("a", "saerom", ["어! 너도 물보라시티에 왔구나! 나야, 새롬!"], "b"),
        page("b", "saerom", ["3번 도로 개울, 네가 다시 흐르게 했다며? 오는 길에 다들 그 이야기야.", first], "c"),
        page("c", "saerom", ["우리 길동무들이 그동안 얼마나 컸는지 겨뤄 보자!"], inp=opts(
            ("좋아, 해 보자!", "yes", ev("fight_saerom")),
            ("잠깐만, 준비할게", "no", [ESC]))))
dialogues.update({
    "c2_gate": dlg(
        page("a", "gate", ["3번 도로로 가세요? 조심하세요.", "어젯밤에는 개울물이 다리 위까지 찼다가 아침에야 조금 빠졌어요."], "b"),
        page("b", "gate", ["비도 안 왔는데 이상하죠. 은솔숲의 나루 씨도 전화로 걱정하더라고요.", "'표지판 다음은 물길일지도 모른다'고요. 다리 근처를 살펴봐 주시면 고맙겠어요."], inp=ESC)),
    "c2_maru": dlg(
        page("a", "maru", ["어이쿠, 손님이네! 다리 구경 왔어? 튼튼하지? 하하!"], "b"),
        page("b", "maru", ["저기 북쪽 개울목 보여? 내가 돌을 좀 쌓아 뒀지.", "물이 길 말고 습지로 넓게 퍼지라고 말이야."], "c"),
        page("c", "maru", ["길이 잠기면 사람 발길이 끊기고, 그러면 숲도 물도 조용해져. 좋은 일 아니야?"], inp=opts(
            ("돌을 치워 주세요", "fight", goto("d")),
            ("(준비하고 다시 온다)", "leave", [ESC]))),
        page("d", "maru", ["하하, 그건 안 되지. 나는 고요단의 마루.", "웃는 얼굴이라고 물렁하진 않아. 자, 와 봐!"], inp=ev("fight_maru"))),
    "c2_maru_won": dlg(
        page("a", "maru", ["하하하! 졌네, 졌어. 좋아, 오늘은 내가 물러날게."], "b"),
        page("b", "maru", ["돌은 네가 치워. 무겁지? 그게 길을 돌보는 무게야.", "또 보자고, 꼬마 여행자!"], "c"),
        narr("c", ["포켓몬들과 함께 개울목의 돌을 하나씩 치웠다.", "막혔던 물이 다시 아래로 흐르기 시작했다."], inp=ESC)),
    "c2_maru_lost": dlg(
        page("a", "maru", ["하하, 기운은 좋네! 좀 쉬었다가 또 와. 나는 어디 안 가."], inp=ESC)),
    "c2_maru_idle": dlg(
        page("a", "maru", ["물소리 좋지? 조용하면 더 잘 들려. 하하!"], inp=ESC)),
    "c2_maru_done": dlg(
        page("a", "maru", ["약속은 지켜. 오늘은 돌 안 쌓아. 오늘은 말이야, 하하!"], inp=ESC)),
    "c2_saerom": saerom2("첫 승부가 벌써 옛날 일 같아."),
    "c2_saerom_w": saerom2("첫 승부에서는 내가 졌지. 이번에는 다를걸?"),
    "c2_saerom_l": saerom2("첫 승부에서는 내가 이겼지만, 너라면 그새 훨씬 강해졌을 거야."),
    "c2_saerom_won": dlg(
        page("a", "saerom", ["역시! 너희, 정말 강해졌구나."], "b"),
        page("b", "saerom", ["나는 시티를 조금 더 둘러보고 체육관에 갈 거야. 관장 해라 님은 물 타입을 쓴대.", "다음에 만나면 또 겨루자!"], inp=ESC)),
    "c2_saerom_lost": dlg(
        page("a", "saerom", ["이번에는 내가 이겼다! 그래도 아슬아슬했어.", "포켓몬들을 쉬게 하고 다시 말 걸어 줘. 몇 번이든 좋아!"], inp=ESC)),
    "c2_saerom_idle": dlg(
        page("a", "saerom", ["물보라시티는 물소리가 좋아. 나는 조금 더 구경하다 갈게!"], inp=ESC)),
    "c2_guide": dlg(
        page("a", "guide", ["두 번째 배지, 축하해요! 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'뱃고동항 등대가 요즘 밤마다 꺼진대. 바닷길을 다니는 사람들이 걱정이야.'", "'시간이 되면 들러 봐 주렴.' 하고요."], "c"),
        page("c", "guide", ["뱃고동항은 해안 도로를 따라가면 나와요. 바닷바람이 세니 조심하세요."], inp=ev("heard2"))),
})
SAEROM_TALK = [{"when": {"var": "first_battle", "is": "won"}, "dialogue": "c2_saerom_w"},
               {"when": {"var": "first_battle", "is": "lost"}, "dialogue": "c2_saerom_l"}, {"dialogue": "c2_saerom"}]
C2_REWARD = [{"do": "money", "amount": 1500}, {"do": "give", "item": "cobblemon:great_ball", "count": 3}, {"do": "give", "item": "cobblemon:poke_ball", "count": 5}]
BRIDGE = {"dim": "cbv:hanul", "pos": [818.5, 71, 830.5]}
MB_GATE = {"dim": "cbv:hanul", "pos": [914.5, 71, 822.5]}
G2 = {"dim": "cbv:hanul", "pos": [1024.5, 71, 830.5]}
CH2 = {
    "id": "c2", "name": "막힌 개울", "need_badges": 1, "skip_badges": 3,
    "recap": ["3번 도로 개울목을 돌로 막고 있던", "고요단의 마루와 겨뤄 물길을 다시 열었다.", "물보라시티 입구에서 새롬과 다시 승부하고,", "물보라 체육관에서 두 번째 배지를 얻었다."],
    "skipped": C2_REWARD,
    "steps": [
        {"id": "bridge", "goal": "돌담 동쪽 관리소를 지나 3번 도로 개울 다리를 살펴보자", "at": BRIDGE,
         "talk": {"gate13": "c2_gate", "maru2": "c2_maru"},
         "on": {"fight_maru": [{"do": "battle", "tag": "cbv.q.maru2", "trainer": "goyo_maru_c2", "win": "won_maru", "lose": "lost_maru", "delay": 10}],
                "won_maru": [{"do": "set", "key": "c2_maru", "value": "won"}] + C2_REWARD + [
                    {"do": "journal", "type": "story", "key": "c2_stream", "text": "막혔던 개울이 다시 흘렀다. 마루라는 사람은 웃으면서도 물러서지 않았다."},
                    {"do": "dialogue", "id": "c2_maru_won", "delay": 60},
                    {"do": "sound", "id": "minecraft:ambient.underwater.exit", "volume": 0.8, "pitch": 1.0, "delay": 60},
                    {"do": "next"}],
                "lost_maru": [{"do": "heal"}, {"do": "dialogue", "id": "c2_maru_lost", "delay": 60}]}},
        {"id": "city", "goal": "다리를 건너 물보라시티로 가 보자", "at": MB_GATE,
         "auto": {"arrive": 14}, "on": {"arrive": [{"do": "sound", "id": "minecraft:block.note_block.bell", "volume": 0.6, "pitch": 1.2}, {"do": "next"}]}},
        {"id": "saerom", "goal": "물보라시티 입구에서 새롬이 손을 흔들고 있다. 말을 걸어 보자", "at": MB_GATE,
         "talk": {"saerom1": SAEROM_TALK},
         "on": {"fight_saerom": [{"do": "starter", "when": {"var": "rival", "is": ""}},
                                 {"do": "battle", "tag": "cbv.q.saerom1", "trainer": "saerom1_{rival}", "win": "won_saerom", "lose": "lost_saerom", "delay": 10}],
                "won_saerom": [{"do": "set", "key": "c2_saerom", "value": "won"},
                               {"do": "journal", "type": "story", "key": "c2_saerom", "text": "물보라시티 입구에서 새롬과 다시 겨뤘다. 우리도, 새롬도 그새 많이 자랐다."},
                               {"do": "dialogue", "id": "c2_saerom_won", "delay": 60}, {"do": "next"}],
                "lost_saerom": [{"do": "heal"}, {"do": "dialogue", "id": "c2_saerom_lost", "delay": 60}]}},
        {"id": "gym2", "goal": "물보라 체육관에 도전하자", "at": G2, "auto": {"badges": 2}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym2", "goal": "물보라 체육관 안내원에게 말을 걸어 보자", "at": G2,
         "talk": {"g2guide": "c2_guide"},
         "on": {"heard2": [{"do": "journal", "type": "story", "key": "c2_end", "text": "물보라 체육관에서 두 번째 배지를 얻었다. 해라 관장님이 뱃고동항의 등대가 밤마다 꺼진다고 걱정했다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C2_NPCS = {
    "gate13": {"tag": "cbv.q.gate13"},
    "maru2": {"tag": "cbv.q.maru2", "idle": "c2_maru_idle", "rules": [{"when": {"var": "c2_maru", "is": "won"}, "dialogue": "c2_maru_done"}]},
    "saerom1": {"tag": "cbv.q.saerom1", "idle": "c2_saerom_idle"},
    "g2guide": {"tag": "cbv.q.g2guide"}
}

dialogues.update({
    "c3_gate": dlg(
        page("a", "gate", ["4번 도로를 지나면 뱃고동항이에요.", "그런데 요즘 뱃고동항에서 온 분들이 그러더라고요. 밤마다 등대가 꺼진다고요."], inp=ESC)),
    "c3_kid": dlg(
        page("a", "kid", ["큰일이야! 등대가 밤마다 깜깜해져! 뿌우 하는 뱃고동 소리도 안 나!"], "b"),
        page("b", "kid", ["보따리 아저씨가 그랬어. 회색 옷 입은 사람들이 등대 계단으로 올라가는 걸 봤대."], "c"),
        page("c", "kid", ["등대지기 할아버지가 등대 1층에서 발만 동동 구르고 있어. 좀 도와줘!"], inp=ev("heard_kid"))),
    "c3_keeper": dlg(
        page("a", "keeper", ["여행자님, 위로 올라가면 안 돼요! 회색 옷 사람들이 등대를 차지했어요."], "b"),
        page("b", "keeper", ["밤마다 불빛을 가리고 뱃고동도 막아 버려요. 배들이 항구를 못 찾고 먼바다에서 밤을 새워요."], "c"),
        page("c", "keeper", ["곶의 작은 등대는 제 동생이 지키고 있어서 자리를 못 비우고, 저 혼자서는 어쩔 수가 없네요."], inp=opts(
            ("제가 올라가 볼게요", "go", goto("d")),
            ("(조금 더 준비하고 온다)", "leave", [ESC]))),
        page("d", "keeper", ["정말요? 고마워요. 계단은 가운데 기둥을 감고 올라가요.", "무리하지 말고, 위험하면 바로 내려와요."], inp=ev("keeper_ok"))),
    "c3_keeper_wait": dlg(
        page("a", "keeper", ["계단은 가운데 기둥을 감고 올라가요. 조심해요, 여행자님."], inp=ESC)),
    "c3_goyo_a": dlg(
        page("a", "goyo", ["쉿. 밤바다는 깜깜해야 제맛이야."], "b"),
        page("b", "goyo", ["배들이 길을 잃는다고? 그럼 안 오겠지. 그러면 바다가 조용해져."], inp=opts(
            ("비켜 주세요", "fight", goto("c")),
            ("(조용히 물러난다)", "leave", [ESC]))),
        page("c", "goyo", ["못 비켜. 위에는 아무도 못 올라가!"], inp=ev("fight_a"))),
    "c3_goyo_a_won": dlg(
        page("a", "goyo", ["졌다. 올라가든 말든 마음대로 해.", "나는 못 본 걸로 할게."], inp=ESC)),
    "c3_goyo_a_done": dlg(
        page("a", "goyo", ["나는 여기서 파도 소리나 들을래. 너는 볼일 봐."], inp=ESC)),
    "c3_goyo_b": dlg(
        page("a", "goyo", ["여기까지 올라왔어? 대단하네."], "b"),
        page("b", "goyo", ["위에서 아라 님이 불빛을 가리고 계셔. 방해하면 안 돼."], inp=opts(
            ("등대는 배들의 길이에요", "fight", goto("c")),
            ("(조용히 물러난다)", "leave", [ESC]))),
        page("c", "goyo", ["길, 길, 길. 다들 그 소리야. 좋아, 실력으로 말해!"], inp=ev("fight_b"))),
    "c3_goyo_b_won": dlg(
        page("a", "goyo", ["졌어. 다리에 힘이 풀리네.", "아라 님은 나랑은 달라. 조심해."], inp=ESC)),
    "c3_goyo_b_done": dlg(
        page("a", "goyo", ["아라 님은 꼭대기에 계셔. 나는 여기 좀 앉아 있을게."], inp=ESC)),
    "c3_goyo_lost": dlg(
        page("a", "goyo", ["거봐. 조용히 내려가."], inp=ESC)),
    "c3_goyo_idle": dlg(
        page("a", "goyo", ["쉿. 파도 소리 듣는 중이야."], inp=ESC)),
    "c3_ara": dlg(
        page("a", "ara", ["올라왔네."], "b"),
        page("b", "ara", ["불빛은 배를 부르고, 배는 사람을 부르고, 사람은 소리를 불러.", "나는 그 처음을 끄는 것뿐이야."], "c"),
        page("c", "ara", ["나는 고요단의 아라. 말로 물러날 생각은 없어."], inp=opts(
            ("불을 다시 켜 주세요", "fight", ev("fight_ara")),
            ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c3_ara_won": dlg(
        page("a", "ara", ["졌어. 불은 네 마음대로 해."], "b"),
        page("b", "ara", ["하지만 기억해. 밤이 깜깜했던 때를 바다는 아직 기억하고 있어."], "c"),
        narr("c", ["불빛을 가리던 천을 걷자 등대 불빛이 바다 위로 길게 뻗었다.", "멀리서 뱃고동 소리가 길게 울렸다."], inp=ESC)),
    "c3_ara_lost": dlg(
        page("a", "ara", ["내려가. 밤바다는 조용한 편이 좋아."], inp=ESC)),
    "c3_ara_idle": dlg(
        page("a", "ara", ["조용히 해 줘. 바다를 보는 중이야."], inp=ESC)),
    "c3_ara_done": dlg(
        page("a", "ara", ["불빛은 네가 이겼어. 오늘은 그냥 바다만 보다 갈게."], inp=ESC)),
    "c3_choice": dlg(
        page("a", "goyo", ["아라 님이 가 버렸네. 나는 다리가 풀려서 못 따라갔어."], "b"),
        page("b", "goyo", ["나를 입구 경비원한테 넘길 거야?"], inp=opts(
            ("경비원에게 데려간다", "hand", goto("hand")),
            ("왜 고요단에 들어갔는지 묻는다", "listen", goto("l1")))),
        page("hand", "goyo", ["그래. 잘못한 건 맞으니까. 순순히 갈게."], inp=ev("c3_hand")),
        page("l1", "goyo", ["내 고향 바닷가에 큰 부두가 생겼어. 밤새 불이 켜지고 배가 드나들었지.", "어릴 때 듣던 파도 소리가 어느 날부터 안 들리더라. 그때 고요단을 만났어."], "l2"),
        page("l2", "goyo", ["그래도 배들이 길을 잃고 밤을 새우는 건 생각 못 했어.", "등대지기 할아버지한테 사과하러 갈게. 들어 줘서 고마워."], inp=ev("c3_listen"))),
    "c3_goyo_b_hand": dlg(
        page("a", "goyo", ["경비원 아저씨가 벌로 등대 계단 청소를 시켰어. 할 말이 없지, 뭐."], inp=ESC)),
    "c3_goyo_b_listen": dlg(
        page("a", "goyo", ["등대지기 할아버지한테 사과했어. 계단 청소부터 하래. 열심히 할게."], inp=ESC)),
    "c3_keeper_thanks": dlg(
        page("a", "keeper", ["불빛이 돌아왔어요! 뱃고동 소리 들었어요? 고마워요, 정말 고마워요."], "b"),
        page("b", "keeper", ["이건 등대지기들이 조금씩 모아 둔 거예요. 받아 주세요.", "뱃고동 체육관의 빛나 관장님도 소식을 들으면 기뻐하실 거예요."], inp=ev("keeper_thanks"))),
    "c3_keeper_idle": dlg(
        page("a", "keeper", ["오늘 밤도 불빛이 멀리까지 닿겠어요. 여행자님 덕분이에요."], inp=ESC)),
    "c3_keeper2_thanks": dlg(
        page("a", "keeper2", ["형님한테 들었어요! 큰 등대 불빛이 여기 곶에서도 보여요.", "바다에 나간 배들을 대신해서 고맙다는 말을 전할게요."], inp=ESC)),
    "c3_guide": dlg(
        page("a", "guide", ["세 번째 배지, 축하해요! 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'등대 일은 고마워. 그런데 네온시티 야시장 불도 이상하대.'", "'전기 일이라 내가 가 보고 싶지만 체육관을 비울 수가 없어. 광장 정류장에서 네온행 버스를 타 봐.'"], "c"),
        page("c", "guide", ["네온시티는 배지 3개가 있으면 들어갈 수 있어요. 이제 가실 수 있겠네요."], inp=ev("heard3"))),
})
def g3_talk(k, done): return [{"when": {"var": "c3_" + k, "is": "won"}, "dialogue": done}, {"dialogue": "c3_goyo_" + k}]
def g3_on(k, other):
    return {
        "fight_" + k: [{"do": "battle", "tag": "cbv.q.goyo3" + k, "trainer": "goyo_c3_" + k, "win": "won_" + k, "lose": "lost_" + k, "delay": 10}],
        "won_" + k: [{"do": "set", "key": "c3_" + k, "value": "won"},
                     {"do": "dialogue", "id": "c3_goyo_%s_won" % k, "delay": 60},
                     {"do": "next", "when": {"var": "c3_" + other, "is": "won"}}],
        "lost_" + k: [{"do": "heal"}, {"do": "dialogue", "id": "c3_goyo_lost", "delay": 60}]}
g3 = {}
g3.update(g3_on("a", "b")); g3.update(g3_on("b", "a"))
CHOICE_TEXTS = {"hand": "등대에서 붙잡은 단원을 경비원에게 맡겼다. 잘못은 잘못이니까.",
                "listen": "등대에서 만난 단원의 이야기를 들었다. 조용한 바닷가를 그리워하는 마음은 알 것 같았다."}
def choice_on(v):
    return [{"do": "set", "key": "c3_choice", "value": v},
            {"do": "journal", "type": "story", "key": "c3_choice", "by": "c3_choice", "texts": CHOICE_TEXTS}, {"do": "next"}]
LH1 = {"dim": "cbv:hanul", "pos": [1495.5, 71, 833.5]}
C3_REWARD = [{"do": "money", "amount": 2500}]
B_AFTER = [{"when": {"var": "c3_choice", "is": "hand"}, "dialogue": "c3_goyo_b_hand"},
           {"when": {"var": "c3_choice", "is": "listen"}, "dialogue": "c3_goyo_b_listen"},
           {"when": {"var": "c3_b", "is": "won"}, "dialogue": "c3_goyo_b_done"}]
CH3 = {
    "id": "c3", "name": "꺼진 등대", "need_badges": 2, "skip_badges": 4,
    "recap": ["밤마다 꺼지던 뱃고동 등대를 올라", "고요단의 아라와 겨뤄 불빛을 되찾았다.", "남은 단원의 일은 스스로 정했고,", "뱃고동 체육관에서 세 번째 배지를 얻었다."],
    "skipped": C3_REWARD,
    "steps": [
        {"id": "harbor", "goal": "해안 도로 공사 관리소를 지나 4번 도로로 뱃고동항에 가 보자", "at": {"dim": "cbv:hanul", "pos": [1404.5, 71, 830.5]},
         "auto": {"arrive": 16}, "talk": {"gate24": "c3_gate"},
         "on": {"arrive": [{"do": "sound", "id": "minecraft:block.note_block.bell", "volume": 0.6, "pitch": 1.2}, {"do": "next"}]}},
        {"id": "rumor", "goal": "뱃고동 등대 앞이 웅성거린다. 광장의 꼬마에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [1500.5, 71, 834.5]},
         "talk": {"bgkid": "c3_kid", "keeper1": "c3_keeper"},
         "on": {"heard_kid": [{"do": "next"}], "keeper_ok": [{"do": "goto", "step": "climb"}]}},
        {"id": "keeper", "goal": "등대 1층의 등대지기에게 말을 걸어 보자", "at": LH1,
         "talk": {"keeper1": "c3_keeper"}, "on": {"keeper_ok": [{"do": "next"}]}},
        {"id": "climb", "goal": "등대를 오르며 회색 옷 사람들을 막자 (1층, 중간층)", "at": {"dim": "cbv:hanul", "pos": [1488.5, 71, 830.5]},
         "at_any": [{"pos": [1488.5, 71, 830.5], "when": {"var": "c3_a", "not": "won"}}, {"pos": [1488.5, 86, 830.5], "when": {"var": "c3_b", "not": "won"}}],
         "talk": {"goyo3a": g3_talk("a", "c3_goyo_a_done"), "goyo3b": g3_talk("b", "c3_goyo_b_done"), "keeper1": "c3_keeper_wait"}, "on": g3},
        {"id": "ara", "goal": "등대 꼭대기로 올라가자", "at": {"dim": "cbv:hanul", "pos": [1494.5, 101, 831.5]},
         "talk": {"ara3": "c3_ara", "keeper1": "c3_keeper_wait"},
         "on": {"fight_ara": [{"do": "battle", "tag": "cbv.q.ara3", "trainer": "goyo_ara_c3", "win": "won_ara", "lose": "lost_ara", "delay": 10}],
                "won_ara": [{"do": "set", "key": "c3_ara", "value": "won"},
                            {"do": "journal", "type": "story", "key": "c3_light", "text": "등대에 다시 불이 들어왔다. 바다 위의 배들이 길을 찾았다."},
                            {"do": "dialogue", "id": "c3_ara_won", "delay": 60},
                            {"do": "sound", "id": "minecraft:item.goat_horn.sound.0", "volume": 0.9, "pitch": 0.8, "delay": 140},
                            {"do": "next"}],
                "lost_ara": [{"do": "heal"}, {"do": "dialogue", "id": "c3_ara_lost", "delay": 60}]}},
        {"id": "choice", "goal": "중간층에 남은 단원에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [1488.5, 86, 830.5]},
         "talk": {"goyo3b": "c3_choice", "keeper1": "c3_keeper_wait"},
         "on": {"c3_hand": choice_on("hand"), "c3_listen": choice_on("listen")}},
        {"id": "report", "goal": "등대지기에게 소식을 전하자", "at": LH1,
         "talk": {"keeper1": "c3_keeper_thanks"},
         "on": {"keeper_thanks": C3_REWARD + [{"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym3", "goal": "뱃고동 체육관에 도전하자", "at": {"dim": "cbv:hanul", "pos": [1589.5, 71, 826.5]}, "auto": {"badges": 3}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym3", "goal": "뱃고동 체육관 안내원에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [1589.5, 71, 826.5]},
         "talk": {"g3guide": "c3_guide"},
         "on": {"heard3": [{"do": "journal", "type": "story", "key": "c3_end", "text": "뱃고동 체육관에서 세 번째 배지를 얻었다. 빛나 관장님이 네온시티 야시장의 불이 이상하다고 했다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C3_NPCS = {
    "gate24": {"tag": "cbv.q.gate24"},
    "bgkid": {"tag": "cbv.q.bgkid"},
    "keeper1": {"tag": "cbv.q.keeper1", "idle": "c3_keeper", "rules": [{"when": {"var": "c3_ara", "is": "won"}, "dialogue": "c3_keeper_idle"}]},
    "keeper2": {"tag": "cbv.q.keeper2", "rules": [{"when": {"var": "c3_ara", "is": "won"}, "dialogue": "c3_keeper2_thanks"}]},
    "goyo3a": {"tag": "cbv.q.goyo3a", "idle": "c3_goyo_idle", "rules": [{"when": {"var": "c3_a", "is": "won"}, "dialogue": "c3_goyo_a_done"}]},
    "goyo3b": {"tag": "cbv.q.goyo3b", "idle": "c3_goyo_idle", "rules": B_AFTER},
    "ara3": {"tag": "cbv.q.ara3", "idle": "c3_ara_idle", "rules": [{"when": {"var": "c3_ara", "is": "won"}, "dialogue": "c3_ara_done"}]},
    "g3guide": {"tag": "cbv.q.g3guide"}
}

dialogues.update({
    "c4_toll": dlg(page("a", "toll", ["다리를 건너 5번 도로를 따라가면 네온시티예요.", "요즘은 야시장이 어둡다고들 하던데, 밤길 조심하세요."], inp=ESC)),
    "c4_danbi": dlg(
        page("a", "danbi", ["어서 와요, 라고 하고 싶은데 보다시피 이 모양이에요.", "가판대 등불이 밤마다 하나씩 사라져요. 등불 없는 야시장에 누가 오겠어요."], "b"),
        page("b", "danbi", ["발자국 옆에는 늘 초승달 무늬 천 조각이 떨어져 있었어요.", "검은 겉옷을 입은 사람들이 서쪽 골목, 북쪽 네거리, 동쪽 건물 앞에서 서성이는 걸 봤다는 손님도 있고요."], "c"),
        page("c", "danbi", ["경찰관님은 혼자라 세 곳을 다 볼 수가 없대요. 여행자님, 혹시 좀 봐 줄 수 있어요?"], inp=opts(
            ("제가 찾아볼게요", "yes", goto("d")), ("(조금 뒤에 다시 온다)", "no", [ESC]))),
        page("d", "danbi", ["고마워요! 등불을 찾으면 야시장에서 제일 맛있는 걸로 대접할게요."], inp=ev("c4_accept"))),
    "c4_danbi_wait": dlg(page("a", "danbi", ["서쪽 골목, 북쪽 네거리, 동쪽 건물 앞이에요. 조심해요."], inp=ESC)),
    "c4_danbi_thanks": dlg(
        page("a", "danbi", ["등불이 돌아왔어요! 봐요, 벌써 손님들 발소리가 들려요."], "b"),
        page("b", "danbi", ["이건 야시장 상인들이 모은 거예요. 그리고 약속한 대로, 다음에 오면 제일 맛있는 걸로 대접할게요.", "네온 체육관의 송이 관장님도 야시장 단골이에요. 인사해 봐요."], inp=ev("c4_thanks"))),
    "c4_danbi_done": dlg(page("a", "danbi", ["어서 와요! 등불 켜진 네온 야시장이에요. 천천히 구경해요."], inp=ESC)),
    "c4_police_done": dlg(page("a", "police4", ["초승달 무늬 사람들은 타일러서 돌려보냈어요. 등불도 다 돌려받았고요.", "도와줘서 고마워요. 야시장이 다시 환해졌네요."], inp=ESC)),
    "c4_goyo": dlg(
        page("a", "goyo", ["쉿. 여기 온 건 못 본 걸로 해 줘."], "b"),
        page("b", "goyo", ["등불이 꺼지면 사람들은 일찍 집에 가. 그러면 밤이 밤다워지지."], inp=opts(
            ("등불을 돌려주세요", "fight", ev("c4_fight")), ("(조용히 물러난다)", "leave", [ESC])))),
    "c4_goyo_won": dlg(page("a", "goyo", ["졌어. 등불은 저 상자에 있어. 가져가.", "시끄러운 밤이 그렇게 좋은가."], inp=ESC)),
    "c4_goyo_done": dlg(page("a", "goyo", ["등불은 돌려줬잖아. 나는 조용히 별이나 볼래."], inp=ESC)),
    "c4_goyo_lost": dlg(page("a", "goyo", ["거봐. 어두운 데서는 우리가 더 잘 보여."], inp=ESC)),
    "c4_goyo_idle": dlg(page("a", "goyo", ["쉿. 지나가던 길 가."], inp=ESC)),
    "c4_hangyeol": dlg(
        page("a", "hangyeol", ["등불을 되찾은 게 너구나. 수고했다."], "b"),
        page("b", "hangyeol", ["나는 한결. 예전에는 레인저였지. 지금은 그냥 길을 걷는 사람이고."], "c"),
        page("c", "hangyeol", ["초승달 무늬는 고요단의 표시야. 그 사람들은 나쁜 마음으로 시작한 게 아니란다.", "길이 닿기 전의 조용한 한울을 그리워할 뿐이지. 다만 방법이 틀렸어."], "d"),
        page("d", "hangyeol", ["길을 잇는다는 건 불을 켜는 일이기도 하고, 조용한 자리를 남겨 두는 일이기도 해.", "네 길 위에서 그 답을 찾아보렴. 저기, 네 친구가 기다리는구나."], inp=ev("c4_heard_h"))),
    "c4_hangyeol_idle": dlg(page("a", "hangyeol", ["네온의 밤은 밝구나. 예전에는 별이 더 잘 보였는데."], inp=ESC)),
    "c4_hangyeol_done": dlg(page("a", "hangyeol", ["서쪽 들녘 쪽 길이 요즘 어수선하다더구나. 조심해서 가렴."], inp=ESC)),
    "c4_saerom": dlg(
        page("a", "saerom", ["야시장 등불, 네가 찾아 줬다며! 나는 등대 소식 듣고 뱃고동항에서 막 건너왔는데 또 한발 늦었네."], "b"),
        page("b", "saerom", ["좋아. 등불도 켜졌으니 여기서 세 번째 승부 어때? 이번에는 내 파트너도 다 컸거든!"], inp=opts(
            ("좋아, 승부하자", "yes", ev("c4_fight_s")), ("잠깐만, 준비하고 올게", "no", [ESC])))),
    "c4_saerom_won": dlg(
        page("a", "saerom", ["또 졌다! 그래도 이번에는 진짜 아슬아슬했지?"], "b"),
        page("b", "saerom", ["나는 야시장 구경 좀 하고 체육관에 갈래. 송이 관장님, 풀 타입이래.", "다음에는 들녘에서 보자!"], inp=ESC)),
    "c4_saerom_lost": dlg(page("a", "saerom", ["이겼다! 그래도 다시 하면 모르지. 준비되면 또 말 걸어 줘!"], inp=ESC)),
    "c4_saerom_idle": dlg(page("a", "saerom", ["네온 야시장은 밤이 진짜래. 나는 여기서 구경 좀 할게!"], inp=ESC)),
    "c4_saerom_done": dlg(page("a", "saerom", ["꼬치가 진짜 맛있어. 너도 먹어 봐! 나는 조금 더 있다 갈게."], inp=ESC)),
    "c4_guide": dlg(
        page("a", "guide", ["네 번째 배지, 축하해요! 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'야시장 등불 고마워요. 그런데 들녘 농부님들이 그러는데, 6번 도로 허수아비가 하나씩 사라진대요.'", "'서문 관리소를 지나 들녘시티에 가면 한번 살펴봐 줄래요?'"], inp=ev("c4_heard"))),
})
def c4_on(k):
    o = [x for x in "abc" if x != k]
    pair = lambda x, y: "c4_" + "".join(sorted([x, y]))
    return {"c4_fight": [{"do": "battle", "tag": "cbv.q.goyo4" + k, "trainer": "goyo_c4_" + k, "win": "c4_won_" + k, "lose": "c4_lost", "delay": 10}],
            "c4_won_" + k: None}
C4_REWARD = [{"do": "money", "amount": 3500}, {"do": "give", "item": "cobblemon:ultra_ball", "count": 3}]
def c4_won(k):
    y, z = [x for x in "abc" if x != k]
    pr = lambda p, q: "c4_" + "".join(sorted([p, q]))
    return [{"do": "set", "key": "c4_" + k, "value": "won"},
            {"do": "set", "key": pr(k, y), "value": "won", "when": {"var": "c4_" + y, "is": "won"}},
            {"do": "set", "key": pr(k, z), "value": "won", "when": {"var": "c4_" + z, "is": "won"}},
            {"do": "dialogue", "id": "c4_goyo_won", "delay": 60},
            {"do": "set", "key": "c4_lamps", "value": "won", "when": {"var": pr(y, z), "is": "won"}},
            {"do": "journal", "type": "story", "key": "c4_lamps", "text": "야시장의 등불을 모두 되찾았다. 초승달 무늬는 고요단의 표시였다.", "when": {"var": pr(y, z), "is": "won"}},
            {"do": "next", "when": {"var": pr(y, z), "is": "won"}}]
c4_lamp_on = {"c4_lost": [{"do": "heal"}, {"do": "dialogue", "id": "c4_goyo_lost", "delay": 60}]}
for k in "abc":
    c4_lamp_on["c4_fight_" + k] = [{"do": "battle", "tag": "cbv.q.goyo4" + k, "trainer": "goyo_c4_" + k, "win": "c4_won_" + k, "lose": "c4_lost", "delay": 10}]
    c4_lamp_on["c4_won_" + k] = c4_won(k)
    d = json.loads(json.dumps(dialogues["c4_goyo"]).replace("cbvq c4_fight", "cbvq c4_fight_" + k))
    dialogues["c4_goyo_" + k] = d
dialogues.pop("c4_goyo")
MARKET = {"dim": "cbv:hanul", "pos": [1520.5, 72, 447.5]}
CH4 = {
    "id": "c4", "name": "불 꺼진 야시장", "need_badges": 3, "skip_badges": 5,
    "recap": ["등불이 사라진 네온 야시장에서", "초승달 무늬를 단 고요단 단원 셋을 찾아 등불을 되찾았다.", "옛 레인저 한결을 만났고, 새롬과 세 번째로 겨뤘다.", "네온 체육관에서 네 번째 배지를 얻었다."],
    "skipped": C4_REWARD,
    "steps": [
        {"id": "neon", "goal": "다리 요금소를 지나 5번 도로나 버스로 네온시티에 가 보자", "at": {"dim": "cbv:hanul", "pos": [1497.5, 72, 512.5]},
         "auto": {"arrive": 16}, "talk": {"toll35": "c4_toll"}, "on": {"arrive": [{"do": "next"}]}},
        {"id": "market", "goal": "야시장이 어둡다. 상인 단비에게 말을 걸어 보자", "at": MARKET,
         "talk": {"danbi": "c4_danbi"}, "on": {"c4_accept": [{"do": "journal", "type": "story", "key": "c4_market", "text": "네온 야시장의 등불이 밤마다 사라진다고 한다. 단비 씨 대신 세 곳을 살펴보기로 했다."}, {"do": "next"}]}},
        {"id": "lamps", "goal": "검은 겉옷을 입은 세 사람을 찾자 (야시장 간판에서 서쪽 50칸 골목 · 북쪽 네거리 · 거리 동쪽 끝에서 35칸 더)", "at": {"dim": "cbv:hanul", "pos": [1535.5, 72, 427.5]},
         "at_any": [{"pos": [1452.5, 72, 451.5], "when": {"var": "c4_a", "not": "won"}}, {"pos": [1535.5, 72, 427.5], "when": {"var": "c4_b", "not": "won"}}, {"pos": [1583.5, 72, 449.5], "when": {"var": "c4_c", "not": "won"}}],
         "talk": {"danbi": "c4_danbi_wait",
                  "goyo4a": [{"when": {"var": "c4_a", "is": "won"}, "dialogue": "c4_goyo_done"}, {"dialogue": "c4_goyo_a"}],
                  "goyo4b": [{"when": {"var": "c4_b", "is": "won"}, "dialogue": "c4_goyo_done"}, {"dialogue": "c4_goyo_b"}],
                  "goyo4c": [{"when": {"var": "c4_c", "is": "won"}, "dialogue": "c4_goyo_done"}, {"dialogue": "c4_goyo_c"}]},
         "on": c4_lamp_on},
        {"id": "hangyeol", "goal": "야시장 간판 아래에서 누군가 기다리고 있다", "at": {"dim": "cbv:hanul", "pos": [1502.5, 72, 452.5]},
         "talk": {"hangyeol": "c4_hangyeol", "danbi": "c4_danbi_wait"},
         "on": {"c4_heard_h": [{"do": "set", "key": "c4_hangyeol", "value": "met"}, {"do": "journal", "type": "story", "key": "c4_hangyeol", "text": "옛 레인저 한결 씨를 만났다. 고요단은 길이 닿기 전의 조용한 한울을 그리워한다고 했다."}, {"do": "next"}]}},
        {"id": "saerom", "goal": "야시장 가운데에서 새롬이 기다린다", "at": {"dim": "cbv:hanul", "pos": [1515.5, 72, 450.5]},
         "talk": {"saerom4": "c4_saerom"},
         "on": {"c4_fight_s": [{"do": "starter", "when": {"var": "rival", "is": ""}},
                               {"do": "battle", "tag": "cbv.q.saerom4", "trainer": "saerom4_{rival}", "win": "c4_won_s", "lose": "c4_lost_s", "delay": 10}],
                "c4_won_s": [{"do": "set", "key": "c4_saerom", "value": "won"}, {"do": "journal", "type": "story", "key": "c4_saerom", "text": "등불이 켜진 야시장에서 새롬과 세 번째로 겨뤘다. 새롬의 파트너도 다 자라 있었다."},
                             {"do": "dialogue", "id": "c4_saerom_won", "delay": 60}, {"do": "next"}],
                "c4_lost_s": [{"do": "heal"}, {"do": "dialogue", "id": "c4_saerom_lost", "delay": 60}]}},
        {"id": "thanks", "goal": "단비에게 소식을 전하자", "at": MARKET, "talk": {"danbi": "c4_danbi_thanks"},
         "on": {"c4_thanks": C4_REWARD + [{"do": "set", "key": "c4_done", "value": "yes"}, {"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym4", "goal": "네온 체육관에 도전하자", "at": {"dim": "cbv:hanul", "pos": [1581.5, 72, 273.5]}, "auto": {"badges": 4}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym4", "goal": "네온 체육관 안내원에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [1581.5, 72, 273.5]},
         "talk": {"g4guide": "c4_guide"},
         "on": {"c4_heard": [{"do": "journal", "type": "story", "key": "c4_end", "text": "네온 체육관에서 네 번째 배지를 얻었다. 송이 관장님이 6번 도로의 허수아비가 사라진다고 했다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C4_NPCS = {
    "toll35": {"tag": "cbv.q.toll35"},
    "danbi": {"tag": "cbv.q.danbi", "rules": [{"when": {"var": "c4_done", "is": "yes"}, "dialogue": "c4_danbi_done"}]},
    "police4": {"tag": "cbv.q.police4", "rules": [{"when": {"var": "c4_lamps", "is": "won"}, "dialogue": "c4_police_done"}]},
    "hangyeol": {"tag": "cbv.q.hangyeol", "idle": "c4_hangyeol_idle", "rules": [{"when": {"var": "c4_hangyeol", "is": "met"}, "dialogue": "c4_hangyeol_done"}]},
    "saerom4": {"tag": "cbv.q.saerom4", "idle": "c4_saerom_idle", "rules": [{"when": {"var": "c4_saerom", "is": "won"}, "dialogue": "c4_saerom_done"}]},
    "g4guide": {"tag": "cbv.q.g4guide"},
}
for k in "abc":
    C4_NPCS["goyo4" + k] = {"tag": "cbv.q.goyo4" + k, "idle": "c4_goyo_idle", "rules": [{"when": {"var": "c4_" + k, "is": "won"}, "dialogue": "c4_goyo_done"}]}

dialogues.update({
    "c5_gate": dlg(page("a", "gate", ["6번 도로를 지나면 들녘시티예요.", "도로 가운데 허수아비 지기님이 요즘 울상이던데, 지나는 길에 들러 봐 주세요."], inp=ESC)),
    "c5_scare": dlg(
        page("a", "scare", ["여행자님, 혹시 오는 길에 허수아비 못 봤어? 내가 여기 세워 둔 게 밤사이 사라졌어!"], "b"),
        page("b", "scare", ["짚 한 올 안 남기고 통째로 없어졌어. 발자국은 들녘 쪽으로 나 있고, 옆에는 초승달 무늬 천 조각이 떨어져 있었지."], "c"),
        page("c", "scare", ["들녘 논밭에는 허수아비가 다섯이나 더 있어. 그것들까지 없어지면 농부님들이 큰일이야.", "들녘에 가거든 좀 살펴봐 줄래?"], inp=opts(
            ("살펴볼게요", "yes", goto("d")), ("(조금 뒤에 다시 온다)", "no", [ESC]))),
        page("d", "scare", ["고마워! 들녘 동문 앞에 늘 서 있는 아이가 있어. 그 애가 뭘 봤을지도 몰라."], inp=ev("c5_accept"))),
    "c5_scare_done": dlg(page("a", "scare", ["들녘 허수아비를 지켜 줬다며? 고마워! 나는 여기 새 허수아비를 다시 만들 거야. 이번에는 더 멋지게."], inp=ESC)),
    "c5_saerom": dlg(
        page("a", "saerom", ["어, 왔구나! 나 여기 관장 가시님한테 어제 졌어. 독에 걸리면 생각보다 빨리 지치더라."], "b"),
        page("b", "saerom", ["허수아비? 아, 그러고 보니 어젯밤에 검은 겉옷 입은 두 사람이 남쪽 논 쪽으로 가는 걸 봤어.", "한 명은 덩치가 크고, 한 명은 조용한 언니였어."], "c"),
        page("c", "saerom", ["그 전에 언덕 위 약방 할아버지한테 들러 봐. 들녘 일은 그분이 제일 잘 아셔. 해독제도 챙기고!", "나는 여기서 특훈 좀 더 하고 다시 도전할 거야."], inp=ev("c5_heard_s"))),
    "c5_saerom_idle": dlg(page("a", "saerom", ["나는 새롬! 들녘 체육관은 독 타입이래. 해독제를 넉넉히 챙겨 가!"], inp=ESC)),
    "c5_saerom_after": dlg(page("a", "saerom", ["해독제는 넉넉히 챙겼지? 나도 곧 다시 도전할 거야. 먼저 가서 기다려!"], inp=ESC)),
    "c5_grandpa": dlg(
        page("a", "grandpa", ["허수아비라. 그건 새를 쫓는 물건이 아니란다. 밤길에 논둑을 알려 주는 길잡이지."], "b"),
        page("b", "grandpa", ["길잡이를 치우는 사람들이라면 초승달 무늬겠구나. 조용한 밤을 되찾겠다는 사람들이지.", "그 마음을 나는 조금 안단다. 내 밑에서 약초를 배우던 아이도 늘 그런 말을 했거든."], "c"),
        page("c", "grandpa", ["독도 잘 쓰면 약이고, 고요도 지나치면 독이 되는 법이야.", "남쪽 논 허수아비가 제일 크단다. 노린다면 거기일 게다."], inp=ev("c5_heard_g"))),
    "c5_maru": dlg(
        page("a", "maru", ["또 너냐. 개울에서는 신세를 졌지."], "b"),
        page("b", "maru", ["이번에는 못 비킨다. 허수아비가 없어지면 밤 논둑에 사람 발길이 끊겨. 그게 대장의 뜻이야."], inp=opts(
            ("허수아비는 길잡이예요", "fight", ev("c5_fight_m")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c5_maru_won": dlg(page("a", "maru", ["또 졌군. 힘으로는 안 되는 건가.", "아라, 뒤를 부탁한다."], inp=ESC)),
    "c5_maru_done": dlg(page("a", "maru", ["허수아비는 안 건드릴 테니 그만 봐라. 나는 좀 쉬어야겠다."], inp=ESC)),
    "c5_ara_wait": dlg(page("a", "ara", ["마루가 먼저야. 나는 그다음."], inp=ESC)),
    "c5_ara": dlg(
        page("a", "ara", ["등대에서 봤지. 너는 불을 켜는 쪽이고, 나는 끄는 쪽이야."], "b"),
        page("b", "ara", ["한 번 더 묻자. 밤이 깜깜하면 안 되는 이유가 뭐야?"], inp=opts(
            ("길을 잃는 사람이 생겨요", "fight", ev("c5_fight_a")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c5_ara_won": dlg(
        page("a", "ara", ["졌어. 두 번이나."], "b"),
        page("b", "ara", ["북동쪽 밭 허수아비 밑에 낡은 수첩을 두고 왔어. 대장이 아끼던 건데, 대장 것은 아니야.", "원래 주인에게 가는 편이 낫겠지. 네가 가져가."], "c"),
        narr("c", ["마루와 아라는 허수아비를 그대로 두고 논둑 너머로 물러났다."], inp=ESC)),
    "c5_ara_done": dlg(page("a", "ara", ["오늘은 별이 잘 보이네. 허수아비 그림자도 나쁘지 않아."], inp=ESC)),
    "c5_lost": dlg(page("a", "goyo", ["물러나. 밤은 조용한 편이 좋아."], inp=ESC)),
    "c5_idle_m": dlg(page("a", "maru", ["볼일 없으면 지나가라."], inp=ESC)),
    "c5_idle_a": dlg(page("a", "ara", ["조용히 해 줘. 논에 바람 지나가는 소리를 듣는 중이야."], inp=ESC)),
    "c5_note": dlg(
        narr("a", ["허수아비 발치에 낡은 수첩이 놓여 있다. 표지에 '한울 레인저 · 한결'이라고 적혀 있다."], "b"),
        narr("b", ["안에는 길이 놓이기 전 한울의 숲길과 밤하늘이 빼곡히 그려져 있다.", "마지막 장에는 두 사람의 이름이 나란히 적혀 있는데, 한 이름은 번져서 읽을 수 없다."], inp=opts(
            ("한결 씨에게 편지로 부친다", "hangyeol", ev("c5_note_h")),
            ("다솜 박사님께 보내 기록으로 남긴다", "prof", ev("c5_note_p"))))),
    "c5_farmer": dlg(
        page("a", "farmer", ["남쪽 논 허수아비를 지켜 준 게 자네라며! 밤에 논둑 걷다가 빠질 뻔한 게 한두 번이 아니거든."], "b"),
        page("b", "farmer", ["이건 들녘 농부들이 모은 걸세. 체육관의 가시 관장한테도 가 보게. 무뚝뚝해도 들녘 일이라면 귀를 기울이는 사람이야."], inp=ev("c5_thanks"))),
    "c5_guide": dlg(
        page("a", "guide", ["다섯 번째 배지, 축하해요! 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'허수아비 일은 들었다. 길을 잇는 쪽이 꼭 옳은지는, 더 걸어 보고 답해라.'", "'북쪽 본사 보안 게이트에 방문 등록을 해 뒀다. 하늘타워에서 별이나 보고 와라.'"], "c"),
        page("c", "guide", ["관장님이 저렇게 길게 말씀하신 건 처음이에요. 마음에 드셨나 봐요."], inp=ev("c5_heard"))),
})
NOTE_TEXTS = {"hangyeol": "허수아비 밑에서 찾은 낡은 레인저 수첩을 한결 씨에게 부쳤다. 주인에게 돌아가는 게 맞다고 생각했다.",
              "prof": "허수아비 밑에서 찾은 낡은 레인저 수첩을 다솜 박사님께 보냈다. 길이 놓이기 전의 한울이 기록으로 남을 것이다."}
def note_on(v):
    return [{"do": "set", "key": "c5_choice", "value": v},
            {"do": "journal", "type": "story", "key": "c5_choice", "by": "c5_choice", "texts": NOTE_TEXTS},
            {"do": "sound", "id": "minecraft:item.book.page_turn", "volume": 1.0, "pitch": 0.9}, {"do": "next"}]
C5_REWARD = [{"do": "money", "amount": 4500}, {"do": "give", "item": "cobblemon:hyper_potion", "count": 3}]
PADDY = {"dim": "cbv:hanul", "pos": [1082.5, 72, 465.5]}
CH5 = {
    "id": "c5", "name": "사라진 허수아비", "need_badges": 4, "skip_badges": 6,
    "recap": ["6번 도로의 허수아비가 사라진 일을 따라 들녘에 가서", "남쪽 논에서 고요단의 마루와 아라를 차례로 이겼다.", "허수아비 밑의 낡은 레인저 수첩은 스스로 갈 곳을 정했고,", "들녘 체육관에서 다섯 번째 배지를 얻었다."],
    "skipped": C5_REWARD,
    "steps": [
        {"id": "road6", "goal": "네온 서문 관리소를 지나 6번 도로의 허수아비 지기를 찾아가자", "at": {"dim": "cbv:hanul", "pos": [1269.5, 72, 383.5]},
         "talk": {"gate46": "c5_gate", "scare": "c5_scare"},
         "on": {"c5_accept": [{"do": "journal", "type": "story", "key": "c5_road", "text": "6번 도로의 허수아비가 밤사이 사라졌다. 발자국은 들녘 쪽으로 나 있었다."}, {"do": "next"}]}},
        {"id": "gatekid", "goal": "들녘 동문 앞에 서 있는 아이에게 물어보자", "at": {"dim": "cbv:hanul", "pos": [1158.5, 72, 392.5]},
         "talk": {"saerom5": "c5_saerom"}, "on": {"c5_heard_s": [{"do": "next"}]}},
        {"id": "grandpa", "goal": "언덕 위 약방 천독당의 할아버지를 찾아가자", "at": {"dim": "cbv:hanul", "pos": [1045.5, 81, 325.5]},
         "talk": {"grandpa5": "c5_grandpa", "saerom5": "c5_saerom_after"}, "on": {"c5_heard_g": [{"do": "next"}]}},
        {"id": "paddy", "goal": "남쪽 논의 큰 허수아비로 가 보자", "at": PADDY,
         "talk": {"maru5": [{"when": {"var": "c5_maru", "is": "won"}, "dialogue": "c5_maru_done"}, {"dialogue": "c5_maru"}],
                  "ara5": [{"when": {"var": "c5_maru", "is": "won"}, "dialogue": "c5_ara"}, {"dialogue": "c5_ara_wait"}],
                  "saerom5": "c5_saerom_after"},
         "on": {"c5_fight_m": [{"do": "battle", "tag": "cbv.q.maru5", "trainer": "goyo_maru_c5", "win": "c5_won_m", "lose": "c5_lost", "delay": 10}],
                "c5_won_m": [{"do": "set", "key": "c5_maru", "value": "won"}, {"do": "heal"}, {"do": "dialogue", "id": "c5_maru_won", "delay": 60}],
                "c5_fight_a": [{"do": "battle", "tag": "cbv.q.ara5", "trainer": "goyo_ara_c5", "win": "c5_won_a", "lose": "c5_lost", "delay": 10, "when": {"var": "c5_maru", "is": "won"}}],
                "c5_won_a": [{"do": "set", "key": "c5_ara", "value": "won", "when": {"var": "c5_maru", "is": "won"}},
                             {"do": "journal", "type": "story", "key": "c5_scarecrow", "text": "들녘 남쪽 논의 허수아비를 지켰다. 마루와 아라는 '대장의 뜻'이라고 했다.", "when": {"var": "c5_maru", "is": "won"}},
                             {"do": "dialogue", "id": "c5_ara_won", "delay": 60, "when": {"var": "c5_maru", "is": "won"}},
                             {"do": "next", "when": {"var": "c5_maru", "is": "won"}}],
                "c5_lost": [{"do": "heal"}, {"do": "dialogue", "id": "c5_lost", "delay": 60}]}},
        {"id": "notebook", "goal": "북동쪽 밭 허수아비 밑을 살펴보자", "at": {"dim": "cbv:hanul", "pos": [1096.5, 72, 322.5]},
         "talk": {"note5": "c5_note", "saerom5": "c5_saerom_after"},
         "on": {"c5_note_h": note_on("hangyeol"), "c5_note_p": note_on("prof")}},
        {"id": "farmer", "goal": "체육관 북쪽의 들녘 농부에게 소식을 전하자", "at": {"dim": "cbv:hanul", "pos": [1030.5, 72, 434.5]},
         "talk": {"farmer5": "c5_farmer", "saerom5": "c5_saerom_after"},
         "on": {"c5_thanks": C5_REWARD + [{"do": "set", "key": "c5_done", "value": "yes"}, {"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym5", "goal": "들녘 체육관에 도전하자", "at": {"dim": "cbv:hanul", "pos": [1044.5, 72, 458.5]}, "auto": {"badges": 5}, "talk": {"saerom5": "c5_saerom_after"}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym5", "goal": "들녘 체육관 안내원에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [1044.5, 72, 458.5]},
         "talk": {"g5guide": "c5_guide"},
         "on": {"c5_heard": [{"do": "journal", "type": "story", "key": "c5_end", "text": "들녘 체육관에서 다섯 번째 배지를 얻었다. 가시 관장님은 더 걸어 보고 답하라고 했다. 북쪽 게이트 너머가 하늘타워시티다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C5_NPCS = {
    "gate46": {"tag": "cbv.q.gate46"},
    "scare": {"tag": "cbv.q.scare", "rules": [{"when": {"var": "c5_ara", "is": "won"}, "dialogue": "c5_scare_done"}]},
    "saerom5": {"tag": "cbv.q.saerom5", "idle": "c5_saerom_idle", "rules": [{"when": {"var": "c5_done", "is": "yes"}, "dialogue": "c5_saerom_after"}]},
    "grandpa5": {"tag": "cbv.q.grandpa5"},
    "maru5": {"tag": "cbv.q.maru5", "idle": "c5_idle_m", "rules": [{"when": {"var": "c5_maru", "is": "won"}, "dialogue": "c5_maru_done"}]},
    "ara5": {"tag": "cbv.q.ara5", "idle": "c5_idle_a", "rules": [{"when": {"var": "c5_ara", "is": "won"}, "dialogue": "c5_ara_done"}]},
    "note5": {"tag": "cbv.q.note5"},
    "farmer5": {"tag": "cbv.q.farmer5"},
    "g5guide": {"tag": "cbv.q.g5guide"},
}

dialogues.update({
    "c6_daon": dlg(page("a", "daon", ["7번 도로 끝이 하늘타워시티예요. 별을 보러 오는 분들이 많죠.", "그런데 요즘은 밤마다 타워 옥상 망원경에 검은 천이 씌워진대요. 안내원 은하 씨가 속상해하더라고요."], inp=ESC)),
    "c6_eunha": dlg(
        page("a", "eunha", ["어서 오세요, 하늘타워예요. 라고 반갑게 말하고 싶은데, 요즘 일이 좀 있어요."], "b"),
        page("b", "eunha", ["밤마다 누가 옥상 망원경에 검은 천을 씌우고, 광장 별자리 등불도 가려 놓아요.", "천 귀퉁이에는 초승달 무늬가 있었고요. 별을 못 본 아이들이 울면서 돌아갔어요."], "c"),
        page("c", "eunha", ["낮에는 검은 겉옷 입은 사람들이 서쪽 길, 동쪽 길, 체육관 앞길에서 서성여요.", "저는 타워를 비울 수가 없어요. 혹시 살펴봐 주실 수 있나요?"], inp=opts(
            ("제가 살펴볼게요", "yes", goto("d")), ("(조금 뒤에 다시 온다)", "no", [ESC]))),
        page("d", "eunha", ["고마워요! 조심하세요. 저는 옥상 계단을 지키고 있을게요."], inp=ev("c6_accept"))),
    "c6_eunha_wait": dlg(page("a", "eunha", ["서쪽 길, 동쪽 길, 체육관 앞길이에요. 무리하지 마세요."], inp=ESC)),
    "c6_eunha_roof": dlg(page("a", "eunha", ["방금 누가 옥상으로 올라갔어요! 계단은 왼쪽이에요. 조심하세요."], inp=ESC)),
    "c6_eunha_thanks": dlg(
        page("a", "eunha", ["망원경 덮개가 벗겨졌어요! 오늘 밤에는 아이들이 별을 볼 수 있겠어요."], "b"),
        page("b", "eunha", ["이건 타워에서 드리는 감사 인사예요. 별하 관장님께도 꼭 들러 보세요.", "관장님은 별을 읽는 분이라, 여행자님 이야기를 벌써 알고 계실지도 몰라요."], inp=ev("c6_thanks"))),
    "c6_eunha_done": dlg(page("a", "eunha", ["오늘 밤도 별이 잘 보이겠어요. 옥상까지는 계단이에요. 천천히 올라가면서 창밖도 보세요."], inp=ESC)),
    "c6_goyo": dlg(
        page("a", "goyo", ["쉿. 별은 조용한 밤에만 제대로 보여. 그런데 이 도시는 밤새 불을 켜 놓잖아."], "b"),
        page("b", "goyo", ["그래서 가리는 거야. 불빛도, 망원경도. 다들 일찍 자면 하늘은 다시 하늘 것이 돼."], inp=opts(
            ("별은 모두가 보는 거예요", "fight", ev("c6_fight")), ("(조용히 물러난다)", "leave", [ESC])))),
    "c6_goyo_won": dlg(page("a", "goyo", ["졌어. 천은 치울게.", "그래도 한번 생각해 봐. 깜깜한 하늘을 마지막으로 본 게 언제야?"], inp=ESC)),
    "c6_goyo_done": dlg(page("a", "goyo", ["치웠어, 치웠다고. 나는 그냥 해 지는 거나 볼래."], inp=ESC)),
    "c6_goyo_lost": dlg(page("a", "goyo", ["거봐. 오늘 밤도 조용하겠네."], inp=ESC)),
    "c6_goyo_idle": dlg(page("a", "goyo", ["쉿. 하늘 보는 중이야."], inp=ESC)),
    "c6_ara": dlg(
        page("a", "ara", ["세 번째네. 등대, 논, 그리고 여기."], "b"),
        page("b", "ara", ["여기는 한울에서 하늘에 제일 가까운 곳이야. 대장은 여기서 보는 밤하늘을 제일 좋아했어.", "길이 놓이고 불이 켜지기 전에는 말이야."], "c"),
        page("c", "ara", ["나는 그 하늘을 돌려드리고 싶을 뿐이야. 막을 거면 이번에도 실력으로 해."], inp=opts(
            ("덮개를 벗겨 주세요", "fight", ev("c6_fight_ara")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c6_ara_won": dlg(
        page("a", "ara", ["세 번 다 졌네. 이제는 인정할게. 너는 강해."], "b"),
        page("b", "ara", ["하나만 알려 줄게. 대장은 바다 다리 너머에서 너를 기다릴 거야.", "그리고 대장은 네가 이미 만난 사람이야."], "c"),
        narr("c", ["아라가 덮개를 걷어 내자 망원경 렌즈에 저녁 하늘이 비쳤다.", "첫 별 하나가 타워 위로 떠올랐다."], inp=ESC)),
    "c6_ara_lost": dlg(page("a", "ara", ["내려가. 오늘 밤은 깜깜할 거야."], inp=ESC)),
    "c6_ara_idle": dlg(page("a", "ara", ["조용히 해 줘. 하늘을 보는 중이야."], inp=ESC)),
    "c6_ara_done": dlg(page("a", "ara", ["오늘은 그냥 별만 보다 갈게. 덮개는 안 건드려."], inp=ESC)),
    "c6_guide": dlg(
        page("a", "guide", ["여섯 번째 배지, 축하해요! 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'별이 그러는데, 네 길은 바다를 건넌대. 서쪽 바다 다리 너머 불씨섬이야.'", "'검문소에는 말해 뒀어. 배지 여섯 개면 다리를 건널 수 있을 거야.'"], inp=ev("c6_heard"))),
})
def c6_won(k):
    y, z = [x for x in "abc" if x != k]
    pr = lambda p, q: "c6_" + "".join(sorted([p, q]))
    w = {"var": pr(y, z), "is": "won"}
    return [{"do": "set", "key": "c6_" + k, "value": "won"},
            {"do": "set", "key": pr(k, y), "value": "won", "when": {"var": "c6_" + y, "is": "won"}},
            {"do": "set", "key": pr(k, z), "value": "won", "when": {"var": "c6_" + z, "is": "won"}},
            {"do": "dialogue", "id": "c6_goyo_won", "delay": 60},
            {"do": "set", "key": "c6_cloths", "value": "won", "when": w},
            {"do": "journal", "type": "story", "key": "c6_cloths", "text": "하늘타워시티의 별자리 등불을 가리던 사람들을 막았다. 누군가 타워 옥상으로 올라갔다고 한다.", "when": w},
            {"do": "next", "when": w}]
c6_on = {"c6_lost": [{"do": "heal"}, {"do": "dialogue", "id": "c6_goyo_lost", "delay": 60}]}
C6_SPOTS = {"a": [977.5, 72, -59.5], "b": [1100.5, 72, -93.5], "c": [1040.5, 72, -125.5]}
for k in "abc":
    c6_on["c6_fight_" + k] = [{"do": "battle", "tag": "cbv.q.goyo6" + k, "trainer": "goyo_c6_" + k, "win": "c6_won_" + k, "lose": "c6_lost", "delay": 10}]
    c6_on["c6_won_" + k] = c6_won(k)
    dialogues["c6_goyo_" + k] = json.loads(json.dumps(dialogues["c6_goyo"]).replace("cbvq c6_fight", "cbvq c6_fight_" + k))
dialogues.pop("c6_goyo")
C6_REWARD = [{"do": "money", "amount": 6000}, {"do": "give", "item": "cobblemon:max_potion", "count": 3}]
TOWER1 = {"dim": "cbv:hanul", "pos": [1035.5, 80, -50.5]}
CH6 = {
    "id": "c6", "name": "가려진 별", "need_badges": 5, "skip_badges": 7,
    "recap": ["별을 보는 도시 하늘타워시티에서", "별자리 등불과 망원경을 가리던 고요단 단원 셋을 막고,", "타워 옥상에서 아라와 세 번째로 겨뤄 별빛을 되찾았다.", "별하 체육관에서 여섯 번째 배지를 얻었다."],
    "skipped": C6_REWARD,
    "steps": [
        {"id": "sky", "goal": "들녘 북쪽 본사 보안 게이트를 지나 7번 도로로 하늘타워시티에 가 보자", "at": {"dim": "cbv:hanul", "pos": [1040.5, 72, 61.5]},
         "auto": {"arrive": 16}, "talk": {"daon": "c6_daon"}, "on": {"arrive": [{"do": "next"}]}},
        {"id": "tower", "goal": "하늘타워 1층의 안내원에게 말을 걸어 보자", "at": TOWER1,
         "talk": {"eunha": "c6_eunha"}, "on": {"c6_accept": [{"do": "journal", "type": "story", "key": "c6_tower", "text": "하늘타워의 망원경과 별자리 등불이 밤마다 검은 천에 가려진다고 한다. 은하 씨 대신 세 곳을 살펴보기로 했다."}, {"do": "next"}]}},
        {"id": "cloths", "goal": "검은 겉옷을 입은 세 사람을 찾자 (타워 서쪽 길 · 동쪽 길 · 체육관 앞길)", "at": {"dim": "cbv:hanul", "pos": C6_SPOTS["c"]},
         "at_any": [{"pos": C6_SPOTS[k], "when": {"var": "c6_" + k, "not": "won"}} for k in "abc"],
         "talk": dict([("eunha", "c6_eunha_wait")] + [("goyo6" + k, [{"when": {"var": "c6_" + k, "is": "won"}, "dialogue": "c6_goyo_done"}, {"dialogue": "c6_goyo_" + k}]) for k in "abc"]),
         "on": c6_on},
        {"id": "roof", "goal": "하늘타워 옥상으로 올라가자", "at": {"dim": "cbv:hanul", "pos": [1040.5, 170, -51.5]},
         "talk": {"ara6": "c6_ara", "eunha": "c6_eunha_roof"},
         "on": {"c6_fight_ara": [{"do": "battle", "tag": "cbv.q.ara6", "trainer": "goyo_ara_c6", "win": "c6_won_ara", "lose": "c6_lost_ara", "delay": 10}],
                "c6_won_ara": [{"do": "set", "key": "c6_ara", "value": "won"},
                               {"do": "journal", "type": "story", "key": "c6_stars", "text": "하늘타워 옥상의 망원경 덮개가 벗겨졌다. 아라는 대장이 내가 이미 만난 사람이라고 했다."},
                               {"do": "dialogue", "id": "c6_ara_won", "delay": 60}, {"do": "next"}],
                "c6_lost_ara": [{"do": "heal"}, {"do": "dialogue", "id": "c6_ara_lost", "delay": 60}]}},
        {"id": "report", "goal": "1층의 안내원 은하에게 소식을 전하자", "at": TOWER1, "talk": {"eunha": "c6_eunha_thanks"},
         "on": {"c6_thanks": C6_REWARD + [{"do": "set", "key": "c6_done", "value": "yes"}, {"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym6", "goal": "별하 체육관에 도전하자", "at": {"dim": "cbv:hanul", "pos": [1036.5, 72, -162.5]}, "auto": {"badges": 6}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym6", "goal": "별하 체육관 안내원에게 말을 걸어 보자", "at": {"dim": "cbv:hanul", "pos": [1036.5, 72, -162.5]},
         "talk": {"g6guide": "c6_guide"},
         "on": {"c6_heard": [{"do": "journal", "type": "story", "key": "c6_end", "text": "별하 체육관에서 여섯 번째 배지를 얻었다. 다음 길은 서쪽 바다 다리 너머 불씨섬이다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C6_NPCS = {
    "daon": {"tag": "cbv.q.daon"},
    "eunha": {"tag": "cbv.q.eunha", "rules": [{"when": {"var": "c6_done", "is": "yes"}, "dialogue": "c6_eunha_done"}]},
    "ara6": {"tag": "cbv.q.ara6", "idle": "c6_ara_idle", "rules": [{"when": {"var": "c6_ara", "is": "won"}, "dialogue": "c6_ara_done"}]},
    "g6guide": {"tag": "cbv.q.g6guide"},
}
for k in "abc":
    C6_NPCS["goyo6" + k] = {"tag": "cbv.q.goyo6" + k, "idle": "c6_goyo_idle", "rules": [{"when": {"var": "c6_" + k, "is": "won"}, "dialogue": "c6_goyo_done"}]}

speakers.update({"yongam": sp("화산 연구원 용암"), "gasi": sp("가시")})
dialogues.update({
    "c7_saerom": dlg(
        page("a", "saerom", ["왔구나! 다리 진짜 길지? 나는 중간에 낚시 구경하다가 한참 걸렸어."], "b"),
        page("b", "saerom", ["여기까지 왔으면 배지가 여섯 개라는 거잖아. 나도 그래!", "섬에 들어가기 전에 한 판 하자. 누가 더 컸는지 보게."], inp=opts(
            ("좋아, 하자!", "fight", ev("c7_fight_s")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c7_saerom_won": dlg(
        page("a", "saerom", ["와, 또 졌다. 너는 올 때마다 더 세지네."], "b"),
        page("b", "saerom", ["그런데 있잖아, 아까 검은 겉옷 입은 사람들이 산 쪽으로 가는 걸 봤어.", "마을 남쪽에 화산 연구원이 있대. 그분한테 물어보면 뭔가 알지도 몰라."], inp=ESC)),
    "c7_saerom_lost": dlg(page("a", "saerom", ["이겼다! 그래도 다시 하면 모르지. 준비되면 또 말 걸어 줘!"], inp=ESC)),
    "c7_saerom_idle": dlg(page("a", "saerom", ["바다 냄새랑 유황 냄새가 같이 나. 신기한 섬이야."], inp=ESC)),
    "c7_saerom_done": dlg(page("a", "saerom", ["나는 온천부터 갈래. 너는 체육관 먼저지? 노을 관장님 엄청 뜨겁대!"], inp=ESC)),
    "c7_yongam": dlg(
        page("a", "yongam", ["아, 여행자님. 마침 잘 왔어요. 불씨산 등산로에 세워 둔 길잡이 깃발이 자꾸 뽑혀요."], "b"),
        page("b", "yongam", ["깃발이 없으면 안개 낀 날에 길을 잃기 쉬워요. 그런데 검은 겉옷을 입은 사람들이 '산을 재운다'면서 뽑고 다닌대요.", "산 밑, 마을 남쪽 길, 마을 동쪽 길에서 봤다는 사람이 있어요."], "c"),
        page("c", "yongam", ["나는 관측 기록을 지켜야 해서 자리를 못 떠요. 대신 살펴봐 줄 수 있을까요?"], inp=opts(
            ("제가 가 볼게요", "yes", ev("c7_accept")), ("(조금 있다가 온다)", "no", [ESC])))),
    "c7_yongam_wait": dlg(page("a", "yongam", ["산 밑, 마을 남쪽 길, 마을 동쪽 길이에요. 뜨거운 데는 조심하고요."], inp=ESC)),
    "c7_yongam_crater": dlg(page("a", "yongam", ["방금 누가 전망대 쪽으로 올라갔어요. 등산로는 산 남쪽이에요. 천천히 올라가요."], inp=ESC)),
    "c7_yongam_thanks": dlg(
        page("a", "yongam", ["깃발이 다 제자리로 돌아왔어요! 정말 고마워요."], "b"),
        page("b", "yongam", ["분화구에서 누구를 만났다고요? 그 사람이… 그렇군요.", "불씨산은 잠든 거지 꺼진 게 아니에요. 사람 마음도 그럴지 모르지요."], "c"),
        page("c", "yongam", ["이건 연구소에서 드리는 감사 인사예요. 노을 관장님께도 들러 보세요."], inp=ev("c7_thanks"))),
    "c7_yongam_done": dlg(page("a", "yongam", ["오늘 불씨산은 아주 조용히 숨 쉬고 있어요. 전망대에서 보는 노을이 좋을 거예요."], inp=ESC)),
    "c7_goyo": dlg(
        page("a", "goyo", ["쉿. 이 산은 자고 있어. 사람들이 오르내리니까 자꾸 뒤척이는 거야."], "b"),
        page("b", "goyo", ["깃발이 없으면 아무도 안 올라와. 그러면 산도 푹 자겠지."], inp=opts(
            ("길을 잃는 사람이 생겨요", "fight", ev("c7_fight")), ("(조용히 물러난다)", "leave", [ESC])))),
    "c7_goyo_won": dlg(page("a", "goyo", ["졌어. 깃발은 다시 꽂아 둘게.", "대장은 벌써 위에 올라가 계셔. 네가 올 줄 아시더라."], inp=ESC)),
    "c7_goyo_done": dlg(page("a", "goyo", ["꽂았어, 꽂았다고. 나는 온천에나 갈래."], inp=ESC)),
    "c7_goyo_lost": dlg(page("a", "goyo", ["거봐. 산은 조용한 게 좋아."], inp=ESC)),
    "c7_goyo_idle": dlg(page("a", "goyo", ["쉿. 산이 숨 쉬는 소리 듣는 중이야."], inp=ESC)),
    "c7_gasi": dlg(
        page("a", "gasi", ["왔구나. 더 걸어 보고 답하라고 했지."], "b"),
        narr("b", ["분화구 가장자리에 서 있는 사람은 들녘 체육관의 관장, 가시였다."], "c"),
        page("c", "gasi", ["그래. 고요단은 내가 만들었다.", "길이 놓이기 전의 한울을 기억하나? 밤은 깜깜했고, 숲은 숲의 것이었다."], "d"),
        page("d", "gasi", ["표지판, 등대, 등불, 허수아비, 별. 너는 전부 되돌려 놓았지.", "그래서 묻는다. 길을 잇는 쪽이 정말 옳으냐?"], inp=opts(
            ("길은 사람과 포켓몬을 이어요", "link", ev("c7_say_link")), ("아직 모르겠어요. 그래도 걸어 볼래요", "walk", ev("c7_say_walk"))))),
    "c7_gasi_fight": dlg(
        page("a", "gasi", ["말은 들었다. 이제 네 포켓몬에게 듣겠다.", "관장이 아니라 고요단의 대장으로 상대하마."], inp=opts(
            ("받아들일게요", "fight", ev("c7_fight_gasi")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c7_gasi_won": dlg(
        page("a", "gasi", ["…강하구나. 포켓몬들이 너를 믿고 있어."], "b"),
        page("b", "gasi", ["오늘은 물러나마. 깃발도 그대로 두겠다.", "하지만 내 답은 아직 안 바뀌었다. 배지 여덟 개를 모아서 승리의 길로 와라. 거기서 끝을 내자."], "c"),
        narr("c", ["가시는 분화구를 한 번 내려다보고는 등산로를 따라 내려갔다.", "잠든 화산 위로 노을이 번졌다."], inp=ESC)),
    "c7_gasi_lost": dlg(page("a", "gasi", ["아직이다. 더 걸어 보고 다시 와라."], inp=ESC)),
    "c7_gasi_idle": dlg(page("a", "gasi", ["…조용하군. 이 산은."], inp=ESC)),
    "c7_guide": dlg(
        page("a", "guide", ["일곱 번째 배지, 축하해요! 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'불은 꺼뜨리는 게 아니라 지키는 거야. 그 아저씨한테도 언젠가 전해 줘.'", "'마지막 체육관은 서쪽 바다 건너 바위골시티야. 서쪽 선착장에서 배가 뜰 거야.'"], inp=ev("c7_heard"))),
})
def c7_won(k):
    y, z = [x for x in "abc" if x != k]
    pr = lambda p, q: "c7_" + "".join(sorted([p, q]))
    w = {"var": pr(y, z), "is": "won"}
    return [{"do": "set", "key": "c7_" + k, "value": "won"},
            {"do": "set", "key": pr(k, y), "value": "won", "when": {"var": "c7_" + y, "is": "won"}},
            {"do": "set", "key": pr(k, z), "value": "won", "when": {"var": "c7_" + z, "is": "won"}},
            {"do": "dialogue", "id": "c7_goyo_won", "delay": 60},
            {"do": "set", "key": "c7_flags", "value": "won", "when": w},
            {"do": "journal", "type": "story", "key": "c7_flags", "text": "불씨산 등산로의 길잡이 깃발을 뽑던 사람들을 막았다. 고요단의 대장이 분화구 전망대에 올라가 있다고 한다.", "when": w},
            {"do": "next", "when": w}]
c7_on = {"c7_lost": [{"do": "heal"}, {"do": "dialogue", "id": "c7_goyo_lost", "delay": 60}]}
C7_SPOTS = {"a": [580.5, 72, 56.5], "b": [602.5, 72, 127.5], "c": [670.5, 72, 106.5]}
for k in "abc":
    c7_on["c7_fight_" + k] = [{"do": "battle", "tag": "cbv.q.goyo7" + k, "trainer": "goyo_c7_" + k, "win": "c7_won_" + k, "lose": "c7_lost", "delay": 10}]
    c7_on["c7_won_" + k] = c7_won(k)
    dialogues["c7_goyo_" + k] = json.loads(json.dumps(dialogues["c7_goyo"]).replace("cbvq c7_fight", "cbvq c7_fight_" + k))
dialogues.pop("c7_goyo")
C7_REWARD = [{"do": "money", "amount": 7500}, {"do": "give", "item": "cobblemon:full_restore", "count": 3}]
YONGAM = {"dim": "cbv:hanul", "pos": [641.5, 72, 131.5]}
DECK = {"dim": "cbv:hanul", "pos": [520.5, 141, 61.5]}
GYM7 = {"dim": "cbv:hanul", "pos": [661.5, 72, 84.5]}
def c7_say(v): return [{"do": "set", "key": "c7_choice", "value": v}, {"do": "dialogue", "id": "c7_gasi_fight", "delay": 10}]
CH7 = {
    "id": "c7", "name": "잠든 불씨", "need_badges": 6, "skip_badges": 8,
    "recap": ["바다 다리를 건너 불씨섬에 닿아 새롬과 다시 겨뤘다.", "불씨산 등산로의 깃발을 뽑던 고요단 단원 셋을 막고,", "분화구 전망대에서 고요단의 대장 가시와 마주 섰다.", "불씨섬 체육관에서 일곱 번째 배지를 얻었다."],
    "skipped": C7_REWARD,
    "steps": [
        {"id": "bridge", "goal": "하늘타워시티 서쪽 검문소에서 바다 다리를 건너 불씨섬에 가 보자", "at": {"dim": "cbv:hanul", "pos": [645.5, 72, -59.5]},
         "auto": {"arrive": 16}, "on": {"arrive": [{"do": "next"}]}},
        {"id": "saerom", "goal": "다리 끝 광장에서 기다리는 새롬과 이야기하자", "at": {"dim": "cbv:hanul", "pos": [628.5, 72, -59.5]},
         "talk": {"saerom7": "c7_saerom"},
         "on": {"c7_fight_s": [{"do": "starter", "when": {"var": "rival", "is": ""}},
                               {"do": "battle", "tag": "cbv.q.saerom7", "trainer": "saerom7_{rival}", "win": "c7_won_s", "lose": "c7_lost_s", "delay": 10}],
                "c7_won_s": [{"do": "set", "key": "c7_saerom", "value": "won"}, {"do": "journal", "type": "story", "key": "c7_saerom", "text": "불씨섬 다리 끝 광장에서 새롬과 네 번째로 겨뤘다. 검은 겉옷을 입은 사람들이 산 쪽으로 갔다고 한다."},
                             {"do": "dialogue", "id": "c7_saerom_won", "delay": 60}, {"do": "next"}],
                "c7_lost_s": [{"do": "heal"}, {"do": "dialogue", "id": "c7_saerom_lost", "delay": 60}]}},
        {"id": "prof", "goal": "마을 남쪽의 화산 연구원 용암에게 말을 걸어 보자", "at": YONGAM,
         "talk": {"yongam": "c7_yongam"}, "on": {"c7_accept": [{"do": "journal", "type": "story", "key": "c7_island", "text": "불씨산 등산로의 길잡이 깃발이 자꾸 뽑힌다고 한다. 연구원 용암 씨 대신 세 곳을 살펴보기로 했다."}, {"do": "next"}]}},
        {"id": "flags", "goal": "검은 겉옷을 입은 세 사람을 찾자 (산 밑 등산로 입구 쪽 · 마을 남쪽 길 · 마을 동쪽 길)", "at": {"dim": "cbv:hanul", "pos": C7_SPOTS["a"]},
         "at_any": [{"pos": C7_SPOTS[k], "when": {"var": "c7_" + k, "not": "won"}} for k in "abc"],
         "talk": dict([("yongam", "c7_yongam_wait")] + [("goyo7" + k, [{"when": {"var": "c7_" + k, "is": "won"}, "dialogue": "c7_goyo_done"}, {"dialogue": "c7_goyo_" + k}]) for k in "abc"]),
         "on": c7_on},
        {"id": "crater", "goal": "불씨산 분화구 전망대로 올라가 보자", "at": DECK,
         "talk": {"gasi7": [{"when": {"var": "c7_choice", "is": ""}, "dialogue": "c7_gasi"}, {"dialogue": "c7_gasi_fight"}], "yongam": "c7_yongam_crater"},
         "on": {"c7_say_link": c7_say("link"), "c7_say_walk": c7_say("walk"),
                "c7_fight_gasi": [{"do": "battle", "tag": "cbv.q.gasi7", "trainer": "goyo_boss_c7", "win": "c7_won_gasi", "lose": "c7_lost_gasi", "delay": 10}],
                "c7_won_gasi": [{"do": "set", "key": "c7_gasi", "value": "won"},
                                {"do": "journal", "type": "story", "key": "c7_crater", "text": "불씨산 분화구에서 고요단의 대장을 만났다. 들녘 체육관의 관장 가시였다. 가시는 배지 여덟 개를 모아 승리의 길로 오라고 했다."},
                                {"do": "dialogue", "id": "c7_gasi_won", "delay": 60}, {"do": "next"}],
                "c7_lost_gasi": [{"do": "heal"}, {"do": "dialogue", "id": "c7_gasi_lost", "delay": 60}]}},
        {"id": "report", "goal": "화산 연구원 용암에게 소식을 전하자", "at": YONGAM, "talk": {"yongam": "c7_yongam_thanks"},
         "on": {"c7_thanks": C7_REWARD + [{"do": "set", "key": "c7_done", "value": "yes"}, {"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym7", "goal": "불씨섬 체육관에 도전하자", "at": GYM7, "auto": {"badges": 7}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym7", "goal": "불씨섬 체육관 안내원에게 말을 걸어 보자", "at": GYM7,
         "talk": {"g7guide": "c7_guide"},
         "on": {"c7_heard": [{"do": "journal", "type": "story", "key": "c7_end", "text": "불씨섬 체육관에서 일곱 번째 배지를 얻었다. 마지막 체육관은 서쪽 바다 건너 바위골시티에 있다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C7_NPCS = {
    "saerom7": {"tag": "cbv.q.saerom7", "idle": "c7_saerom_idle", "rules": [{"when": {"var": "c7_saerom", "is": "won"}, "dialogue": "c7_saerom_done"}]},
    "yongam": {"tag": "cbv.q.yongam", "rules": [{"when": {"var": "c7_done", "is": "yes"}, "dialogue": "c7_yongam_done"}]},
    "gasi7": {"tag": "cbv.q.gasi7", "idle": "c7_gasi_idle"},
    "g7guide": {"tag": "cbv.q.g7guide"},
}
for k in "abc":
    C7_NPCS["goyo7" + k] = {"tag": "cbv.q.goyo7" + k, "idle": "c7_goyo_idle", "rules": [{"when": {"var": "c7_" + k, "is": "won"}, "dialogue": "c7_goyo_done"}]}

speakers.update({"moru": sp("항만 감독 모루")})
dialogues.update({
    "c8_moru": dlg(
        page("a", "moru", ["배에서 내린 트레이너구먼. 바위골에 잘 왔네. 그런데 때가 좀 안 좋아."], "b"),
        page("b", "moru", ["11번 도로에는 돌이 구르면 울리는 낙석 경보 종이 세 개 있어. 그게 어젯밤에 전부 없어졌지 뭔가.", "종이 없으면 길을 닫아야 해. 그러면 새벽마을로 가는 길이 끊겨."], "c"),
        page("c", "moru", ["검은 겉옷 입은 자들이 종을 들고 시내로 들어오는 걸 봤다는 사람이 있어. 아랫단, 바위 광장, 윗단 남쪽이야.", "나는 부두를 비울 수가 없네. 자네가 좀 찾아봐 주겠나?"], inp=opts(
            ("제가 찾아볼게요", "yes", ev("c8_accept")), ("(조금 있다가 온다)", "no", [ESC])))),
    "c8_moru_wait": dlg(page("a", "moru", ["아랫단, 바위 광장, 윗단 남쪽이야. 계단이 많으니 천천히 다니게."], inp=ESC)),
    "c8_moru_top": dlg(page("a", "moru", ["종은 돌아왔는데, 윗단 북쪽 전망 자리에 누가 서 있다더군. 조심하게."], inp=ESC)),
    "c8_moru_thanks": dlg(
        page("a", "moru", ["종 세 개가 다 제자리에 걸렸어! 이제 11번 도로를 닫지 않아도 돼."], "b"),
        page("b", "moru", ["고요단이 흩어지고 있다고? 그래도 대장이라는 자는 아직 남았겠지.", "길은 누가 대신 지켜 주는 게 아니야. 걷는 사람이 지키는 거지."], "c"),
        page("c", "moru", ["이건 항구 사람들이 모은 사례일세. 한모 관장한테도 들러 보게. 말은 없어도 다 보고 있는 양반이야."], inp=ev("c8_thanks"))),
    "c8_moru_done": dlg(page("a", "moru", ["오늘은 종소리가 조용하구먼. 돌이 안 구른다는 뜻이지. 좋은 날이야."], inp=ESC)),
    "c8_goyo": dlg(
        page("a", "goyo", ["쉿. 이 종, 시끄럽잖아. 돌이 구를 때마다 골짜기가 다 울려."], "b"),
        page("b", "goyo", ["종이 없으면 길이 닫혀. 길이 닫히면 산은 다시 조용해지지. 대장의 마지막 부탁이야."], inp=opts(
            ("종을 돌려주세요", "fight", ev("c8_fight")), ("(조용히 물러난다)", "leave", [ESC])))),
    "c8_goyo_won": dlg(page("a", "goyo", ["졌어. 종은 가져가.", "솔직히 나도 이제 잘 모르겠어. 길이 없어지면 나는 집에 어떻게 가지?"], inp=ESC)),
    "c8_goyo_done": dlg(page("a", "goyo", ["종은 돌려줬잖아. 나는 배 시간이나 알아볼래."], inp=ESC)),
    "c8_goyo_lost": dlg(page("a", "goyo", ["거봐. 골짜기는 조용한 게 좋아."], inp=ESC)),
    "c8_goyo_idle": dlg(page("a", "goyo", ["쉿. 메아리 듣는 중이야."], inp=ESC)),
    "c8_ara": dlg(
        page("a", "ara", ["또 만났네. 이번에는 싸우러 온 게 아니야."], "b"),
        page("b", "ara", ["대장이 누군지 이제 알지? 나는 그분이 옳다고 믿었어. 그런데 네가 되돌려 놓은 곳마다 사람들이 웃더라."], "c"),
        page("c", "ara", ["마루는 끝까지 대장 곁에 있겠대. 나는… 모르겠어. 너라면 어떻게 할래?"], inp=opts(
            ("같이 길을 지켜요", "join", ev("c8_say_join")), ("그건 스스로 정해야 해요", "self", ev("c8_say_self"))))),
    "c8_ara_after": dlg(page("a", "ara", ["…고마워. 조금 더 생각해 볼게. 마루는 저기 있어. 말로는 안 비킬 거야."], inp=ESC)),
    "c8_ara_idle": dlg(page("a", "ara", ["바위골 바다는 저녁에 구리색이 돼. 그건 좋더라."], inp=ESC)),
    "c8_ara_end": dlg(page("a", "ara", ["나는 여기서 배를 기다릴게. 승리의 길에서는 네가 답을 들려줘."], inp=ESC)),
    "c8_maru": dlg(
        page("a", "maru", ["왔구나. 종은 다 찾았겠지. 그럴 줄 알았다."], "b"),
        page("b", "maru", ["나는 대장을 따라 여기까지 왔다. 옳은지 그른지는 이제 상관없어. 끝까지 가는 게 내 길이다."], inp=opts(
            ("그럼 승부로 정해요", "fight", ev("c8_fight_maru")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c8_maru_won": dlg(
        page("a", "maru", ["…졌다. 깨끗하게 졌어."], "b"),
        page("b", "maru", ["대장은 승리의 길 동굴에 계신다. 한울의 마지막 길을 직접 닫으시겠대.", "배지 여덟 개를 모아서 가라. 대장을 멈출 수 있는 건 이제 너뿐이다."], "c"),
        narr("c", ["마루는 겉옷을 벗어 난간에 걸어 두고 계단을 내려갔다.", "골짜기 아래에서 종소리가 한 번 길게 울렸다."], inp=ESC)),
    "c8_maru_lost": dlg(page("a", "maru", ["아직 멀었다. 다시 와라."], inp=ESC)),
    "c8_maru_idle": dlg(page("a", "maru", ["…바람이 세군."], inp=ESC)),
    "c8_guide": dlg(
        page("a", "guide", ["여덟 번째 배지, 축하해요! 한울의 배지를 전부 모으셨네요. 관장님이 전해 달라고 하신 말이 있어요."], "b"),
        page("b", "guide", ["'길은 걷는 놈이 지킨다. 솔숲시티 북쪽 승리의길 검문소로 가라.'", "'가시 그 친구, 예전에는 나랑 이 산길을 같이 닦았다. 데리고 내려와라.'"], inp=ev("c8_heard"))),
})
def c8_won(k):
    y, z = [x for x in "abc" if x != k]
    pr = lambda p, q: "c8_" + "".join(sorted([p, q]))
    w = {"var": pr(y, z), "is": "won"}
    return [{"do": "set", "key": "c8_" + k, "value": "won"},
            {"do": "set", "key": pr(k, y), "value": "won", "when": {"var": "c8_" + y, "is": "won"}},
            {"do": "set", "key": pr(k, z), "value": "won", "when": {"var": "c8_" + z, "is": "won"}},
            {"do": "dialogue", "id": "c8_goyo_won", "delay": 60},
            {"do": "set", "key": "c8_bells", "value": "won", "when": w},
            {"do": "journal", "type": "story", "key": "c8_bells", "text": "바위골시티에서 11번 도로의 낙석 경보 종 세 개를 되찾았다. 윗단 북쪽 전망 자리에 누군가 서 있다고 한다.", "when": w},
            {"do": "next", "when": w}]
c8_on = {"c8_lost": [{"do": "heal"}, {"do": "dialogue", "id": "c8_goyo_lost", "delay": 60}]}
C8_SPOTS = {"a": [-78.5, 79, 940.5], "b": [-63.5, 87, 952.5], "c": [-49.5, 95, 986.5]}
for k in "abc":
    c8_on["c8_fight_" + k] = [{"do": "battle", "tag": "cbv.q.goyo8" + k, "trainer": "goyo_c8_" + k, "win": "c8_won_" + k, "lose": "c8_lost", "delay": 10}]
    c8_on["c8_won_" + k] = c8_won(k)
    dialogues["c8_goyo_" + k] = json.loads(json.dumps(dialogues["c8_goyo"]).replace("cbvq c8_fight", "cbvq c8_fight_" + k))
dialogues.pop("c8_goyo")
C8_REWARD = [{"do": "money", "amount": 9000}, {"do": "give", "item": "cobblemon:max_revive", "count": 2}]
MORU = {"dim": "cbv:hanul", "pos": [-104.5, 71, 957.5]}
TOP8 = {"dim": "cbv:hanul", "pos": [-50.5, 95, 901.5]}
GYM8 = {"dim": "cbv:hanul", "pos": [-46.5, 96, 948.5]}
def c8_say(v): return [{"do": "set", "key": "c8_choice", "value": v}, {"do": "dialogue", "id": "c8_ara_after", "delay": 10}]
CH8 = {
    "id": "c8", "name": "사라진 종소리", "need_badges": 7, "skip_badges": 9,
    "recap": ["배를 타고 절벽의 도시 바위골시티에 닿았다.", "11번 도로의 낙석 경보 종을 숨긴 고요단 단원 셋을 막고,", "전망 자리에서 망설이는 아라와 이야기하고 마루와 겨뤘다.", "바위골시티 체육관에서 여덟 번째 배지를 얻었다."],
    "skipped": C8_REWARD,
    "steps": [
        {"id": "port", "goal": "불씨섬 서쪽 선착장에서 배를 타고 바위골시티에 가 보자", "at": {"dim": "cbv:hanul", "pos": [-109.5, 71, 950.5]},
         "auto": {"arrive": 16}, "on": {"arrive": [{"do": "next"}]}},
        {"id": "moru", "goal": "부두 앞의 항만 감독 모루에게 말을 걸어 보자", "at": MORU,
         "talk": {"moru": "c8_moru"}, "on": {"c8_accept": [{"do": "journal", "type": "story", "key": "c8_city", "text": "바위골시티에서 11번 도로의 낙석 경보 종 세 개가 사라졌다고 한다. 항만 감독 모루 씨 대신 시내를 찾아보기로 했다."}, {"do": "next"}]}},
        {"id": "bells", "goal": "검은 겉옷을 입은 세 사람을 찾자 (아랫단 · 가운뎃단 바위 광장 · 윗단 남쪽)", "at": {"dim": "cbv:hanul", "pos": C8_SPOTS["a"]},
         "at_any": [{"pos": C8_SPOTS[k], "when": {"var": "c8_" + k, "not": "won"}} for k in "abc"],
         "talk": dict([("moru", "c8_moru_wait")] + [("goyo8" + k, [{"when": {"var": "c8_" + k, "is": "won"}, "dialogue": "c8_goyo_done"}, {"dialogue": "c8_goyo_" + k}]) for k in "abc"]),
         "on": c8_on},
        {"id": "top", "goal": "윗단 북쪽 끝 전망 자리로 가 보자", "at": TOP8,
         "talk": {"ara8": [{"when": {"var": "c8_choice", "is": ""}, "dialogue": "c8_ara"}, {"dialogue": "c8_ara_after"}],
                  "maru8": [{"when": {"var": "c8_choice", "is": ""}, "dialogue": "c8_maru_idle"}, {"dialogue": "c8_maru"}], "moru": "c8_moru_top"},
         "on": {"c8_say_join": c8_say("join"), "c8_say_self": c8_say("self"),
                "c8_fight_maru": [{"do": "battle", "tag": "cbv.q.maru8", "trainer": "goyo_maru_c8", "win": "c8_won_maru", "lose": "c8_lost_maru", "delay": 10}],
                "c8_won_maru": [{"do": "set", "key": "c8_maru", "value": "won"},
                                {"do": "journal", "type": "story", "key": "c8_top", "text": "바위골 전망 자리에서 마루를 이겼다. 아라는 고요단을 떠날지 망설이고 있다. 가시는 승리의 길 동굴에서 한울의 마지막 길을 닫으려 한다."},
                                {"do": "dialogue", "id": "c8_maru_won", "delay": 60}, {"do": "next"}],
                "c8_lost_maru": [{"do": "heal"}, {"do": "dialogue", "id": "c8_maru_lost", "delay": 60}]}},
        {"id": "report", "goal": "항만 감독 모루에게 소식을 전하자", "at": MORU, "talk": {"moru": "c8_moru_thanks"},
         "on": {"c8_thanks": C8_REWARD + [{"do": "set", "key": "c8_done", "value": "yes"}, {"do": "sound", "id": "minecraft:entity.experience_orb.pickup", "volume": 0.7, "pitch": 1.0}, {"do": "next"}]}},
        {"id": "gym8", "goal": "바위골시티 체육관에 도전하자", "at": GYM8, "auto": {"badges": 8}, "on": {"badges": [{"do": "next"}]}},
        {"id": "after_gym8", "goal": "바위골시티 체육관 안내원에게 말을 걸어 보자", "at": GYM8,
         "talk": {"g8guide": "c8_guide"},
         "on": {"c8_heard": [{"do": "journal", "type": "story", "key": "c8_end", "text": "바위골시티 체육관에서 여덟 번째 배지를 얻었다. 한울의 배지를 모두 모았다. 가시는 솔숲시티 북쪽 승리의 길에 있다."}, {"do": "next"}]}}
    ],
    "complete": []
}
C8_NPCS = {
    "moru": {"tag": "cbv.q.moru", "rules": [{"when": {"var": "c8_done", "is": "yes"}, "dialogue": "c8_moru_done"}]},
    "ara8": {"tag": "cbv.q.ara8", "idle": "c8_ara_idle", "rules": [{"when": {"var": "c8_maru", "is": "won"}, "dialogue": "c8_ara_end"}]},
    "maru8": {"tag": "cbv.q.maru8", "idle": "c8_maru_idle"},
    "g8guide": {"tag": "cbv.q.g8guide"},
}
for k in "abc":
    C8_NPCS["goyo8" + k] = {"tag": "cbv.q.goyo8" + k, "idle": "c8_goyo_idle", "rules": [{"when": {"var": "c8_" + k, "is": "won"}, "dialogue": "c8_goyo_done"}]}

dialogues.update({
    "c9_saerom_a": dlg(
        page("a", "saerom", ["왔구나! 배지 여덟 개, 진짜로 다 모았네. 나도 방금 여덟 번째를 땄어."], "b"),
        page("b", "saerom", ["저 굴이 승리의 길이래. 그런데 안에서 검은 겉옷을 봤다는 사람이 있어. 고요단 대장이 길을 막고 있대."], "c"),
        page("c", "saerom", ["나는 여기서 숨 좀 돌리고 따라갈게. 꼭대기 리그 정문에서 만나자.", "거기서 마지막으로 한 판 하는 거야. 약속!"], inp=ev("c9_go"))),
    "c9_saerom_a_idle": dlg(page("a", "saerom", ["먼저 가. 정문에서 봐!"], inp=ESC)),
    "c9_goyo": dlg(
        page("a", "goyo", ["여기까지 왔네. 대장은 이 위 둥근 굴방에 계셔."], "b"),
        page("b", "goyo", ["우리는 마지막까지 남은 둘이야. 그냥 보내 줄 수는 없어."], inp=opts(
            ("지나갈게요", "fight", ev("c9_fight")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c9_goyo_won": dlg(page("a", "goyo", ["…졌다. 올라가.", "대장한테 전해 줘. 우리는 끝까지 있었다고."], inp=ESC)),
    "c9_goyo_done": dlg(page("a", "goyo", ["호수가 조용하네. 이런 조용함이면 나도 좋아."], inp=ESC)),
    "c9_goyo_lost": dlg(page("a", "goyo", ["돌아가. 여기는 마지막 길이야."], inp=ESC)),
    "c9_goyo_idle": dlg(page("a", "goyo", ["쉿. 물소리 듣는 중이야."], inp=ESC)),
    "c9_gasi": dlg(
        page("a", "gasi", ["왔군. 약속대로 배지 여덟 개를 들고."], "b"),
        page("b", "gasi", ["이 산길은 한모와 내가 젊을 때 닦았다. 그때는 길이 사람을 데려오는 게 좋은 일인 줄만 알았지.", "길이 넓어질수록 숲은 시끄러워지고, 포켓몬은 더 깊이 숨었다. 그래서 닫기로 했다. 내가 연 길이니 내가 닫는다."], "c"),
        page("c", "gasi", ["너는 여덟 도시를 걸어서 여기까지 왔다. 마지막으로 묻자. 길은 왜 있어야 하지?"], inp=opts(
            ("걷는 사람이 지키면 돼요", "walk", ev("c9_say_walk")), ("조용한 산도 같이 지킬게요", "quiet", ev("c9_say_quiet"))))),
    "c9_gasi_fight": dlg(
        page("a", "gasi", ["말은 들었다. 이제 그 말이 얼마나 무거운지 보자.", "고요단 대장 가시, 전력으로 간다."], inp=opts(
            ("받아들일게요", "fight", ev("c9_fight_gasi")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c9_gasi_lost": dlg(page("a", "gasi", ["아직 가볍다. 다시 와라. 나는 여기 있다."], inp=ESC)),
    "c9_gasi_idle": dlg(page("a", "gasi", ["…굴 안은 조용하군."], inp=ESC)),
    "c9_gasi_won_walk": dlg(
        page("a", "gasi", ["…졌다. 여덟 도시에서 한 번도 이기지 못했는데, 여기서도 지는군."], "b"),
        page("b", "gasi", ["걷는 사람이 지킨다. 한모가 늘 하던 말이다. 그 녀석 말이 맞았는지도 모르겠다."], "end")),
    "c9_gasi_won_quiet": dlg(
        page("a", "gasi", ["…졌다. 여덟 도시에서 한 번도 이기지 못했는데, 여기서도 지는군."], "b"),
        page("b", "gasi", ["조용한 산도 같이 지킨다고 했나. 그 말을 길을 걷는 쪽에서 듣게 될 줄은 몰랐다."], "end")),
    "c9_end_join": dlg(
        narr("a", ["굴 입구 쪽에서 발소리가 났다. 아라였다."], "b"),
        page("b", "ara", ["대장. 저는 같이 길을 지키기로 했어요. 닫는 게 아니라 돌보는 쪽으로요.", "마루도 아래에서 기다려요. 같이 내려가요."], "c"),
        page("c", "gasi", ["…그래. 고요단은 오늘로 끝이다.", "가라. 길은 열려 있다. 꼭대기에서 네 답을 끝까지 보여 줘라."], inp=ESC)),
    "c9_end_self": dlg(
        narr("a", ["가시는 품에서 접힌 편지 한 장을 꺼냈다. 아라의 글씨였다."], "b"),
        page("b", "gasi", ["'스스로 정했어요. 저는 바위골에서 종을 지키며 살래요.' 라고 적혀 있더군.", "제 길을 제가 정한 거다. 나도 그래야겠지."], "c"),
        page("c", "gasi", ["고요단은 오늘로 끝이다. 나는 한모에게 내려가 보마.", "가라. 길은 열려 있다. 꼭대기에서 네 답을 끝까지 보여 줘라."], inp=ESC)),
    "c9_gasi_after": dlg(page("a", "gasi", ["먼저 올라가라. 나는 이 굴을 한 번 더 보고 내려가겠다."], inp=ESC)),
    "c9_saerom_b": dlg(
        page("a", "saerom", ["왔다! 굴에서 무슨 일이 있었는지 다 들었어. 대장을 이겼다며?"], "b"),
        page("b", "saerom", ["새벽마을에서 처음 싸웠을 때 기억나? 그때부터 나는 계속 네 뒤를 쫓았어.", "이제 리그야. 들어가기 전에 약속대로 마지막 한 판. 봐주기 없기야!"], inp=opts(
            ("좋아, 하자!", "fight", ev("c9_fight_saerom")), ("(준비하고 다시 온다)", "leave", [ESC])))),
    "c9_saerom_won": dlg(
        page("a", "saerom", ["아, 졌다! 그래도 이번이 제일 재미있었어."], "b"),
        page("b", "saerom", ["먼저 들어가. 사천왕 넷에 챔피언까지 다섯 번을 쉬지 않고 이겨야 한대.", "나도 곧 따라갈 거야. 한울에서 제일 먼저 챔피언이 되는 건 양보할게!"], inp=ESC)),
    "c9_saerom_lost": dlg(page("a", "saerom", ["이겼다! 그런데 이대로 리그에 가면 안 되지. 다시 준비해서 와, 기다릴게."], inp=ESC)),
    "c9_saerom_b_idle": dlg(page("a", "saerom", ["여기 바람 진짜 좋다. 한울이 다 보여."], inp=ESC)),
    "c9_saerom_b_done": dlg(page("a", "saerom", ["본관은 저쪽이야. 다섯 번 연속이래. 힘내!"], inp=ESC)),
    "c9_guide": dlg(page("a", "guide", ["한울 포켓몬리그에 오신 것을 환영해요. 서쪽 하늘색 발판에 서면 도전이 시작돼요.", "사천왕 네 분과 챔피언까지, 중간에 쉬는 곳은 없어요. 준비는 포켓몬센터에서 해 주세요."], inp=ESC)),
    "c9_guide_champ": dlg(
        page("a", "guide", ["챔피언 누리 님을 이기셨군요! 전당에 이름을 올려 드릴게요."], "b"),
        narr("b", ["본관 서쪽 벽, 금테 안에 새 이름이 새겨졌다.", "새벽마을에서 시작한 길이 여기까지 이어졌다."], inp=ev("c9_champion"))),
    "c9_epilogue": dlg(
        narr("a", ["정상고원에서 내려다본 한울은 조용했고, 길마다 사람이 걷고 있었다."], "b"),
        page("b", "saerom", ["축하해, 챔피언! 다음에는 내가 도전자야. 각오해."], "c"),
        narr("c", ["한울의 이야기는 여기까지. 하지만 길은 다른 지방으로도 이어져 있다."], inp=ESC)),
    "c9_guide_done": dlg(page("a", "guide", ["전당의 이름은 지워지지 않아요. 언제든 다시 도전하러 오세요."], inp=ESC)),
})
for _d in ("c9_gasi_won_walk", "c9_gasi_won_quiet"):
    dialogues[_d]["pages"][-1]["input"] = ev("c9_gasi_end")
C9_SPOTS = {"a": [239.5, 101, 573.5], "b": [313.5, 103, 606.5]}
def c9_won(k):
    o = "b" if k == "a" else "a"
    w = {"var": "c9_" + o, "is": "won"}
    return [{"do": "set", "key": "c9_" + k, "value": "won"},
            {"do": "dialogue", "id": "c9_goyo_won", "delay": 60},
            {"do": "journal", "type": "story", "key": "c9_lake", "text": "승리의 길 지하 호수에서 마지막까지 남은 고요단 단원 둘을 이겼다. 대장 가시는 위쪽 둥근 굴방에 있다.", "when": w},
            {"do": "next", "when": w}]
c9_on = {"c9_lost": [{"do": "heal"}, {"do": "dialogue", "id": "c9_goyo_lost", "delay": 60}]}
for k in "ab":
    c9_on["c9_fight_" + k] = [{"do": "battle", "tag": "cbv.q.goyo9" + k, "trainer": "goyo_c9_" + k, "win": "c9_won_" + k, "lose": "c9_lost", "delay": 10}]
    c9_on["c9_won_" + k] = c9_won(k)
    dialogues["c9_goyo_" + k] = json.loads(json.dumps(dialogues["c9_goyo"]).replace("cbvq c9_fight", "cbvq c9_fight_" + k))
dialogues.pop("c9_goyo")
C9_REWARD = [{"do": "money", "amount": 15000}, {"do": "give", "item": "cobblemon:rare_candy", "count": 5}]
SHELTER9 = {"dim": "cbv:hanul", "pos": [202.5, 72, 716.5]}
ROUND9 = {"dim": "cbv:hanul", "pos": [302.5, 107, 619.5]}
GATE9 = {"dim": "cbv:hanul", "pos": [247.5, 119, 584.5]}
HALL9 = {"dim": "cbv:hanul", "pos": [202.5, 119, 582.5]}
def c9_say(v): return [{"do": "set", "key": "c9_choice", "value": v}, {"do": "dialogue", "id": "c9_gasi_fight", "delay": 10}]
CH9 = {
    "id": "c9", "name": "마지막 길", "need_badges": 8, "skip_badges": 99,
    "recap": ["승리의 길 쉼터에서 새롬과 리그 정문에서 만나기로 약속했다.", "지하 호수의 고요단을 지나 둥근 굴방에서 대장 가시와 마지막 승부를 겨뤘다.", "정상고원 정문에서 새롬과 겨루고,", "사천왕과 챔피언을 이겨 한울 포켓몬리그의 전당에 이름을 올렸다."],
    "skipped": C9_REWARD,
    "steps": [
        {"id": "shelter", "goal": "솔숲시티 북쪽 검문소를 지나 승리의 길 쉼터로 가자", "at": SHELTER9,
         "auto": {"arrive": 12}, "on": {"arrive": [{"do": "next"}]}},
        {"id": "saerom", "goal": "쉼터에 있는 새롬에게 말을 걸어 보자", "at": SHELTER9,
         "talk": {"saerom9a": "c9_saerom_a"},
         "on": {"c9_go": [{"do": "journal", "type": "story", "key": "c9_start", "text": "승리의 길 쉼터에서 새롬을 만났다. 리그 정문에서 마지막 승부를 하기로 약속했다. 굴 안에는 고요단 대장이 있다고 한다."}, {"do": "next"}]}},
        {"id": "lake", "goal": "승리의 길 굴로 들어가 지하 호수의 고요단 둘을 찾자", "at": {"dim": "cbv:hanul", "pos": C9_SPOTS["a"]},
         "at_any": [{"pos": C9_SPOTS[k], "when": {"var": "c9_" + k, "not": "won"}} for k in "ab"],
         "talk": dict([("saerom9a", "c9_saerom_a_idle")] + [("goyo9" + k, [{"when": {"var": "c9_" + k, "is": "won"}, "dialogue": "c9_goyo_done"}, {"dialogue": "c9_goyo_" + k}]) for k in "ab"]),
         "on": c9_on},
        {"id": "round", "goal": "호수 위쪽 둥근 굴방에서 가시를 만나자", "at": ROUND9,
         "talk": {"gasi9": [{"when": {"var": "c9_choice", "is": ""}, "dialogue": "c9_gasi"}, {"dialogue": "c9_gasi_fight"}]},
         "on": {"c9_say_walk": c9_say("walk"), "c9_say_quiet": c9_say("quiet"),
                "c9_fight_gasi": [{"do": "battle", "tag": "cbv.q.gasi9", "trainer": "goyo_boss_c9", "win": "c9_won_gasi", "lose": "c9_lost_gasi", "delay": 10}],
                "c9_won_gasi": [{"do": "set", "key": "c9_gasi", "value": "won"},
                                {"do": "dialogue", "id": "c9_gasi_won_walk", "delay": 60, "when": {"var": "c9_choice", "is": "walk"}},
                                {"do": "dialogue", "id": "c9_gasi_won_quiet", "delay": 60, "when": {"var": "c9_choice", "not": "walk"}}],
                "c9_gasi_end": [{"do": "dialogue", "id": "c9_end_join", "delay": 10, "when": {"var": "c8_choice", "is": "join"}},
                                {"do": "dialogue", "id": "c9_end_self", "delay": 10, "when": {"var": "c8_choice", "not": "join"}},
                                {"do": "journal", "type": "story", "key": "c9_gasi", "text": "승리의 길 둥근 굴방에서 고요단 대장 가시를 이겼다. 가시는 고요단을 끝내고 길을 열어 두기로 했다."},
                                {"do": "next"}],
                "c9_lost_gasi": [{"do": "heal"}, {"do": "dialogue", "id": "c9_gasi_lost", "delay": 60}]}},
        {"id": "gate", "goal": "윗굴을 지나 정상고원 리그 정문에서 새롬을 만나자", "at": GATE9,
         "talk": {"saerom9b": "c9_saerom_b", "gasi9": "c9_gasi_after"},
         "on": {"c9_fight_saerom": [{"do": "battle", "tag": "cbv.q.saerom9b", "trainer": "saerom9_{rival}", "win": "c9_won_saerom", "lose": "c9_lost_saerom", "delay": 10}],
                "c9_won_saerom": [{"do": "set", "key": "c9_saerom", "value": "won"},
                                  {"do": "journal", "type": "story", "key": "c9_gate", "text": "정상고원 리그 정문에서 새롬과 마지막 승부를 겨뤄 이겼다. 이제 포켓몬리그다."},
                                  {"do": "dialogue", "id": "c9_saerom_won", "delay": 60}, {"do": "next"}],
                "c9_lost_saerom": [{"do": "heal"}, {"do": "dialogue", "id": "c9_saerom_lost", "delay": 60}]}},
        {"id": "league", "goal": "포켓몬리그에 도전해 챔피언이 되고, 본관 안내원에게 말을 걸자", "at": HALL9,
         "talk": {"lgguide": [{"when": {"tag": "cbv.lg.champ"}, "dialogue": "c9_guide_champ"}, {"dialogue": "c9_guide"}], "saerom9b": "c9_saerom_b_done", "gasi9": "c9_gasi_after"},
         "on": {"c9_champion": C9_REWARD + [
                    {"do": "set", "key": "c9_done", "value": "yes"},
                    {"do": "journal", "type": "story", "key": "hanul_hof", "text": "한울 포켓몬리그에서 사천왕과 챔피언 누리를 이기고 전당에 이름을 올렸다."},
                    {"do": "journal", "type": "story", "key": "hanul_story_end", "text": "새벽마을에서 시작한 한울의 여행을 끝까지 걸었다. 길은 걷는 사람이 지킨다."},
                    {"do": "sound", "id": "minecraft:ui.toast.challenge_complete", "volume": 0.8, "pitch": 1.0},
                    {"do": "dialogue", "id": "c9_epilogue", "delay": 40}, {"do": "next"}]}}
    ],
    "complete": []
}
C9_NPCS = {
    "saerom9a": {"tag": "cbv.q.saerom9a", "idle": "c9_saerom_a_idle"},
    "gasi9": {"tag": "cbv.q.gasi9", "idle": "c9_gasi_idle", "rules": [{"when": {"var": "c9_gasi", "is": "won"}, "dialogue": "c9_gasi_after"}]},
    "saerom9b": {"tag": "cbv.q.saerom9b", "idle": "c9_saerom_b_idle", "rules": [{"when": {"var": "c9_saerom", "is": "won"}, "dialogue": "c9_saerom_b_done"}]},
    "lgguide": {"tag": "cbv.q.lgguide", "idle": "c9_guide", "rules": [{"when": {"var": "c9_done", "is": "yes"}, "dialogue": "c9_guide_done"}]},
}
for k in "ab":
    C9_NPCS["goyo9" + k] = {"tag": "cbv.q.goyo9" + k, "idle": "c9_goyo_idle", "rules": [{"when": {"var": "c9_" + k, "is": "won"}, "dialogue": "c9_goyo_done"}]}

quest = {
    "_설명": "메인 퀘스트. 플레이어마다 따로 진행돼요. chapters 의 단계(steps)를 위에서부터 차례로 밟아요. 단계의 talk 는 '인물 → 대화'(조건별로 나누려면 [{when,dialogue}] 목록), on 은 '사건 → 동작 목록'. 동작(do): next(다음 단계), goto(step), set(key,value), starter(by,texts), give(item,count), money(amount), journal(key,text 또는 by+texts), run(command), dialogue(id), battle(tag,trainer,win,lose), title, sound, tag(add/remove), heal. 모든 동작에 when{var,is,not,has_starter,tag,not_tag} 과 delay(틱)를 붙일 수 있어요. 인물은 개체에 붙인 태그로 알아봐요. 관리자: /cbvquest status|event|advance|set|reset|dialogue. 고친 뒤 /cbvcore reload",
    "enabled": False,
    "region": "hanul",
    "dims": ["cbv:hanul"],
    "badge_objective": "cbv.badges",
    "menu_slot": 31,
    "bar": {"enabled": True, "interval": 40, "near": 30},
    "banner": False,
    "texts": {"chapter_done": "이야기가 계속 이어져요"},
    "npcs": {
        "hprof": {"tag": "cbv.q.hprof", "idle": "prof_idle", "rules": [{"when": {"has_starter": False}, "dialogue": "prof_late_starter"}]},
        "saerom0": {"tag": "cbv.q.saerom0", "idle": "pro_saerom_idle"}
    },
    "on": {"late_meet": [{"do": "starter"}] + GIFT},
    "chapters": [{
        "id": "prologue", "name": "첫 발자국", "need_badges": 0, "skip_badges": 1,
        "recap": ["새벽마을 연구소에서 다솜 박사님을 만나", "여행 수첩과 첫 길동무를 얻었다.", "새롬과 첫 승부를 겨루고,", "수첩 견본을 들고 은솔숲으로 향했다."],
        "skipped": GIFT,
        "steps": [
            {"id": "meet_prof", "goal": "새벽마을 연구소에서 다솜 박사님을 만나 보자", "at": LAB,
             "talk": {"hprof": [{"when": {"has_starter": True}, "dialogue": "pro_prof_intro_has"}, {"dialogue": "pro_prof_intro"}]},
             "on": {"hope_pokemon": [{"do": "set", "key": "hope", "value": "pokemon"}],
                    "hope_scenery": [{"do": "set", "key": "hope", "value": "scenery"}],
                    "hope_people": [{"do": "set", "key": "hope", "value": "people"}],
                    "meet": [dict({"do": "starter", "by": "hope"}, **HOPE)] + GIFT + [
                        {"do": "journal", "type": "story", "key": "pro_meet", "when": {"var": "starter_new", "is": "no"},
                         "text": "다솜 박사님께 여행 수첩 이야기를 들었다. 길동무와 함께 한울의 길을 걷기 시작했다."},
                        {"do": "dialogue", "id": "pro_saerom_enter", "delay": 100},
                        {"do": "next"}]}},
            {"id": "first_battle", "goal": "새롬에게 말을 걸어 첫 승부를 해 보자", "at": {"dim": "cbv:hanul", "pos": [182.5, 71, 1112.5]},
             "talk": {"saerom0": "pro_saerom_battle", "hprof": "pro_prof_wait"},
             "on": {"battle": [{"do": "battle", "tag": "cbv.q.saerom0", "trainer": "saerom0_{rival}", "win": "won", "lose": "lost", "delay": 10}],
                    "won": [{"do": "set", "key": "first_battle", "value": "won"},
                            {"do": "journal", "type": "story", "key": "pro_battle", "text": "새롬과 첫 승부를 겨뤄 이겼다. 길동무와 호흡이 척척 맞았다."},
                            {"do": "dialogue", "id": "pro_saerom_won", "delay": 60}, {"do": "next"}],
                    "lost": [{"do": "set", "key": "first_battle", "value": "lost"}, {"do": "heal"},
                             {"do": "journal", "type": "story", "key": "pro_battle", "text": "새롬과 첫 승부를 겨뤘다. 졌지만 길동무와 끝까지 함께 싸웠다."},
                             {"do": "dialogue", "id": "pro_saerom_lost", "delay": 60}, {"do": "next"}]}},
            {"id": "request", "goal": "다솜 박사님께 돌아가 보자", "at": LAB,
             "talk": {"hprof": "pro_prof_request"},
             "on": {"depart": [{"do": "heal"},
                               {"do": "journal", "type": "story", "key": "pro_depart", "text": "박사님께 여행 수첩 견본을 받았다. 은솔숲 관리소의 나루 씨에게 전해 드려야 한다."},
                               {"do": "next"}]}}
        ],
        "complete": []
    }],
    "dialogues": dialogues
}
quest["chapters"].append(CH1)
quest["npcs"].update(C1_NPCS)
if "--c2" in sys.argv:
    quest["chapters"].append(CH2)
    quest["npcs"].update(C2_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c2_")]
if "--c3" in sys.argv:
    quest["chapters"].append(CH3)
    quest["npcs"].update(C3_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c3_")]
if "--c4" in sys.argv:
    quest["chapters"].append(CH4)
    quest["npcs"].update(C4_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c4_")]
if "--c5" in sys.argv:
    quest["chapters"].append(CH5)
    quest["npcs"].update(C5_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c5_")]
if "--c6" in sys.argv:
    quest["chapters"].append(CH6)
    quest["npcs"].update(C6_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c6_")]
if "--c7" in sys.argv:
    quest["chapters"].append(CH7)
    quest["npcs"].update(C7_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c7_")]
if "--c8" in sys.argv:
    quest["chapters"].append(CH8)
    quest["npcs"].update(C8_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c8_")]
if "--c9" in sys.argv:
    quest["chapters"].append(CH9)
    quest["npcs"].update(C9_NPCS)
else:
    [dialogues.pop(k) for k in list(dialogues) if k.startswith("c9_")]
json.dump(quest, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
