# ====================================================================
# game_logic.py の自動テスト(pytest用)
# =====================================================================
from game_logic import(
    create_initial_state,
    get_available_monsters,
    process_action,
    determine_ending,
)

def test_create_initial_state():
    """スライムで開始した時の初期ステータスが正しいか確認"""
    state = create_initial_state("slime")
    assert state["name"]   == "見習いスライム"
    assert state["turn"]   == 1
    assert state["hp"]     == 100
    assert state["max_hp"] == 100 
    assert state["intelligence"] == 10 
    assert state["is_finished"] is False


def test_study_reduces_hp_and_increases_intelligence():
    """「勉強する」で体力が20減り、かしこさが15または25増えることを確認"""
    state = create_initial_state("slime")
    initial_hp = state["hp"]
    initial_int = state["intelligence"]

    update_state,just_finished = process_action(state,"study")

    assert update_state["hp"] == initial_hp - 20
    #通常は+15、大成功(20%)のときは+25
    assert update_state["intelligence"] in (initial_int + 15, initial_int + 25)
    assert update_state["turn"] == 2
    assert just_finished is False 

def test_study_blocked_when_low_hp():
    """【境界値】体力が20未満のとき、勉強できずターンも進まないことを確認"""
    state = create_initial_state("slime")
    state["hp"] = 19 #ギリギリ足りない値

    update_state,just_finished = process_action(state,"study")
    assert update_state["hp"] == 19 
    assert update_state["turn"] == 1 # ターンが進んでないこと
    assert just_finished is False 

def test_rest_does_not_exceed_max_hp():
    """【境界値】「休み」で回復しても、最大体力(max_hp)を超えないことを確認"""
    state = create_initial_state("slime")
    state["hp"] = 90
    state["max_hp"] = 100

    updated_state , _ = process_action(state,"rest")

    assert updated_state["hp"] == 100

def test_play_increases_max_hp():
    """「遊び」で最大体力が20増え、体力が10減ることを確認"""
    state = create_initial_state("slime")

    update_state, _ = process_action(state,"play")

    assert update_state["max_hp"] == 120
    assert update_state["hp"]     == 90
    assert update_state["turn"]   == 2 

def test_unlock_hidden_monsters():
    """過去の最高記録に応じて、隠しモンスター正しく解放されることを確認"""
    # 初期状態(記録0)では隠しキャラは含まない
    initial_monsters = get_available_monsters(best_int=0,best_max_hp=0)
    assert "wizard" not in initial_monsters
    assert "golem" not in initial_monsters 

    # かしこさ120以上で「古代の魔導士」が解放される
    int_monsters = get_available_monsters(best_int=120,best_max_hp=0)
    assert "wizard" in int_monsters
    assert "golem" not in int_monsters 

    # MAX体力180以上で「鋼鉄ゴーレム」が解放される
    hp_monsters = get_available_monsters(best_int=0,best_max_hp=180)
    assert "wizard" not in hp_monsters
    assert "golem" in hp_monsters

def test_ending_on_turn():
    """10ターン目の行動後にエンディングへ到達し、種族名が入ること確認"""
    state = create_initial_state("dragon")
    state["turn"] = 10
    state["intelligence"] = 120 

    updated_state,just_finished = process_action(state,"rest")

    assert updated_state["is_finished"] is True
    assert just_finished is True 
    assert "大賢者" in updated_state["ending"]
    assert "ちびドラゴン" in updated_state["ending"]

def test_determine_ending_branches():
    """賢さの値によって3種類のエンディングに正しく分岐することを確認"""
    state = {"name": "テストスライム","intelligence": 120}
    assert "大賢者" in determine_ending(state)

    state["intelligence"] = 70
    assert "学者" in determine_ending(state)

    state["intelligence"] = 69
    assert "のんびり" in determine_ending(state)

def test_stress_event_triggers_when_stress_reaches_80():
    """ストレスが80以上に達したとき、暴走イベントが発生することを確認"""
    state = create_initial_state("slime")
    state["stress"] = 70 #　勉強すると +15 で 85になりイベントが発生！
    state["hp"] = 100 
    state["intelligence"] = 50

    updated_state , _  = process_action(state,"study")

    assert updated_state["stress"] == 30
    assert updated_state["hp"] == 100 - 20 - 15 # 勉強(-20) + イベント(-15)
    assert "暴走" in updated_state["message"]
