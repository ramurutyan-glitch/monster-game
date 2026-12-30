# game_logic.py (ゲームのルール・計算・データ専用ファイル)
import random

MONSTERS = {
    "slime":{
        "name":"見習いスライム",
        "hp":100,
        "intelligence":10,
        "desc":"バランス型。体力もかしこさも安定して育てやすい!",
        "req_int": 0,
        "req_max_hp":0
    },
    "dragon":{
        "name":"ちびドラゴン",
        "hp":130,
        "intelligence":5,
        "desc":"タフな体力型。たくさん勉強しても疲れにくい!",
        "req_int": 0,
        "req_max_hp":0
    },
    "fairy":{
        "name":"森の妖精",
        "hp":80,
        "intelligence":25,
        "desc":"天才肌のかしこさ型。大賢者を目指しやすいが体力に注意!",
        "req_int": 0,
        "req_max_hp":0
    },
    #★　隠しモンスター1(かしこさの記録で開放)
    "wizard":{
        "name":"古代の魔導士",
        "hp":90,
        "intelligence":40,
        "desc":"【解放】圧倒的な知性を持つ伝説の種族!",
        "req_int": 120,
        "req_max_hp":0
    },
    #★ 隠しモンスター2(MAX体力の記録で開放)
    "golem":{
        "name":"鋼鉄ゴーレム",
        "hp":180,
        "intelligence":5,
        "desc":"【解放】どんな修行にも耐える鉄壁の体力を持つ!",
        "req_int": 0,
        "req_max_hp":180 #過去にMAX体力180以上を達成すると解放
    }
}

#初期状態を作る関数
def create_initial_state(monster_key="slime"):
    monster = MONSTERS.get(monster_key,MONSTERS["slime"])
    return {
        "name" : monster["name"],
        "turn" : 1,                               #　現在のターン
        "max_turn" : 10,                          #　最大ターン
        "hp" : monster["hp"],                     #　体力(0~100)
        "max_hp":monster["hp"],                   #  最初は現在の体力と同じ
        "intelligence" : monster["intelligence"], #　賢さ
        "stress" : 0,            #　ストレス
        "message" : f"{monster['name']}の育成スタート!10ターンで立派のモンスターに育てよう!",
        "is_finished" : False,   #　ゲーム終了フラグ
        "ending" : ""            #　エンディング結果
    }

#解放条件を満たしているモンスターだけを返す関数
def get_available_monsters(best_int,best_max_hp):
    available = {}
    for key ,m in MONSTERS.items():
        if best_int >= m["req_int"] and best_max_hp >= m["req_max_hp"]:
            available[key] = m
    return available

def process_action(state,command):
    """
    現在の state と押された command を受け取り、
    更新後の state と「今回エンディングに到達したか(True/False)」を返す
    """
    if state["is_finished"]:
        return state, False
    # --- 行動ごとのパラメータ計算ロジック ---

    if command == "study":
        #体力不足チェック(境界値の処置)
        if state["hp"] < 20:
            state["message"] = "⚠️ 体力が足りなくて勉強に集中できない!まずは休もう。"
            # session["game_state"] = state 
            return state,False
        
        #ランダム要素(大成功の判定:20%の確立)
        is_great_succes = random.random() < 0.2
        gain_int = 25 if is_great_succes else 15 

        state["intelligence"] += gain_int
        state["hp"]  = max(0,state["hp"] - 20)
        state["stress"] = min(100,state["stress"] + 15)

        if is_great_succes:
            state["message"] = f"✨ 大成功!集中力が爆発し、かしこさが{gain_int}も上がった!"
        else:
            state["message"] = f"📖 しっかり勉強した。かしこさが{gain_int}上がった!"

    elif command == "rest":
        state["hp"] = min(state["max_hp"] , state["hp"]+ 35)
        state["stress"] = max(0,state["stress"] - 30)
        state["message"] = "💤 ぐっすり眠ってリフレッシュした!体力とストレスが回復した。"

    elif command == "play":
        if state["hp"] < 10:
            state["message"] = "⚠️ ヘトヘトで遊ぶ元気がない!まずは休もう。"
            # session["game_state"] = state 
            return state,False
        
        state["max_hp"] += 20 #MAX体力がグングン伸びる!
        state["hp"] = max(0,state["hp"] - 10)
        state["stress"] = max(0,state["stress"] - 15)
        state["message"] = "⚽ 思いっきり遊んで鍛えた!MAX体力が20上がった!"

    # ストレス爆発イベント(ストレス80以上のとき)
    if state["stress"] >= 80:
        state["hp"] = max(0,state["hp"]-15)
        state["intelligence"] = max(0,state["intelligence"] - 5)
        state["stress"] = 30
        state["message"] += "💥ストレスが玄関を超え、暴走してしまった!(体力-15 / かしこさ-5 / ストレスが30にリセット)"
    
    # --- ターン経過と終了判定 --- 
    state["turn"] += 1 
    just_finished = False

    if state["turn"] > state["max_turn"]:
        state["is_finished"] = True 
        just_finished = True
        state["ending"] = determine_ending(state)

    return state,just_finished

def determine_ending(state):
    #エンディング分岐ロジック(if文による判定)
    if state["intelligence"] >= 120:
        return f"👑 【大賢者・{state['name']}】世界一の知性を持つ伝説の存在になった!"
    elif state["intelligence"] >= 70:
        return f"🎓 【学者・{state['name']}】町の図書館でみんなに頼られる存在になった!"
    else:
        return f"🌱 【のんびり・{state['name']}】 平和に楽しく暮らしました!"
            
