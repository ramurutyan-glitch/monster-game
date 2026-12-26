import sqlite3 
# データベース用の関数をまとめておく場所
DB_PATH = "raising_geme.db"
def init_db():
    """テーブルが無ければ自動で作成する関数"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS history(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                intelligence INTEGER,
                max_hp INTEGER DEFAULT 100, 
                ending TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
    conn.commit()
    conn.close()

def save_history(name,intelligence,max_hp,ending):
    """エンディング結果をDBに保存する関数"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO history (name,intelligence,max_hp,ending) VALUES(?,?,?,?)",
        (name,intelligence,max_hp,ending)
    )
    conn.commit()
    conn.close()

def get_history():
    """歴代の育成期録を新しい順に取り出す関数"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # カラム名で取り出せるようにする
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM history ORDER BY id DESC LIMIT 10")
    rows =cursor.fetchall()
    conn.close()
    return rows 

def get_best_stats():
    """過去の全記録の中から、最高のかしこさと最高のMAX体力を返す"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(intelligence),MAX(max_hp) FROM history")
    row =cursor.fetchone()
    conn.close()
    #まだ記録が1件もない場合は(0,0)を返す
    best_int = row[0] if row[0] is not None else 0
    best_max_hp = row[1] if row[1] is not None else 0 
    return best_int,best_max_hp 