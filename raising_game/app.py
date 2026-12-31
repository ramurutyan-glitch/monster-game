# app.py(窓口専用)
import random 
from flask import Flask,request,redirect,url_for,session,render_template
# ★db.pyから3つの関数を読み込む!
from db import init_db,save_history,get_history,get_best_stats
#game_logic 関数を読み込む!
from game_logic import create_initial_state,get_available_monsters,process_action

#Flaskアプリケーションの初期化
app = Flask(__name__)
app.secret_key = "taising_gem_serect_key_dev"
init_db()

@app.route("/",methods=["GET"])
def index():
    """メイン画面を表示する処理"""
    history = get_history()
    best_int,best_max_hp = get_best_stats()
    available_monsters = get_available_monsters(best_int,best_max_hp)
    # まだゲームが始まっていなければ「選択モード(state=None)」で画面へ渡す)
    state = session.get("game_state")
    return render_template(
        "index.html"                    ,
        state       = state             ,
        monsters    = available_monsters,
        history     = history           ,
        best_int    = best_int          ,
        best_max_hp = best_max_hp)

#モンスターを選んでゲームを開始する新しいルート(/start)
@app.route("/start",methods=["POST"])
def start():
    # 押されたボタンのvalue(slime/dragon/fairy)を受け取る
    monster_key = request.form.get("monster","slime")
    session["game_state"] = create_initial_state(monster_key)
    return redirect(url_for("index"))


@app.route("/action",methods=["POST"])
def action():
    """行動ボタン([勉強する][休む])が押されたときの計算処理"""
    try:
        #セッションから現在の状態を取り出す
        state = session.get("game_state")

        #すでにゲーム終了している場合は何もしない
        if not state:
            return redirect(url_for("index"))

        #押されたボタンの種類を取得
        command = request.form.get("command")

        state,just_finished = process_action(state,command)

        if just_finished:
            save_history(state["name"],state["intelligence"],state["max_hp"],state["ending"])

        #更新したデータをセッションに保存し直す(重要!)
        session["game_state"] =state

        # メイン画面へリダイレクト(RPGパターン:再読み込みでの二重送信防止)
        return redirect(url_for("index"))

    except Exception as e:
        return f"処理中にエラーが発生しました:{e}",500

# リセットボタン(/reset)の変更
@app.route("/reset",methods=["POST"])
def reset():
    # 新しいデータで上書きする代わりに、セッションから消す(=選択画面に戻る!)
    session.pop("game_state",None)
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
