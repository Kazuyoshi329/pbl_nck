import os
import json
from datetime import datetime

# ==========================================
# 設定・定数
# ==========================================
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
BOXES_FILE = os.path.join(DATA_DIR, "boxes.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")

def init_db():
    """
    データベース初期化
    データディレクトリやファイルが存在しない場合、初期データを作成する
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    # ユーザーデータ: JSON形式
    if not os.path.exists(USERS_FILE):
        initial_users = [
            {
                "Id": "046579A6722681",
                "username": "user1",
                "passward": "pass1",
                "user_type": "user",
                "IsMember": True,
                "IsRecycling": False,
                "Points": 150
            },
            {
                "Id": None,
                "username": "user2",
                "passward": "pass2",
                "user_type": "user",
                "IsMember": True,
                "IsRecycling": False,
                "Points": 50
            },
            {
                "Id": "ADMIN-001",
                "username": "admin",
                "passward": "admin",
                "user_type": "admin",
                "IsMember": True,
                "IsRecycling": False,
                "Points": 0
            }
        ]
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(initial_users, f, ensure_ascii=False, indent=2)

    # 回収箱データ: JSON形式
    if not os.path.exists(BOXES_FILE):
        initial_boxes = [
            {
                "box_id": "BOX-001",
                "location": "東京駅前",
                "status": "稼働中",
                "fill_level": 0
            },
            {
                "box_id": "BOX-002",
                "location": "新宿公園",
                "status": "稼働中",
                "fill_level": 0
            },
            {
                "box_id": "BOX-003",
                "location": "渋谷交差点",
                "status": "稼働中",
                "fill_level": 0
            }
        ]
        with open(BOXES_FILE, "w", encoding="utf-8") as f:
            json.dump(initial_boxes, f, ensure_ascii=False, indent=2)

    # 履歴データ: JSON形式
    if not os.path.exists(HISTORY_FILE):
        initial_history = [
            {
                "timestamp": datetime.now().isoformat(),
                "username": "system",
                "action": "初期化完了"
            }
        ]
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(initial_history, f, ensure_ascii=False, indent=2)

# ==========================================
# ユーザー管理
# ==========================================
def load_users():
    """ユーザーデータを読み込む"""
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_users(users_list):
    """ユーザーデータを保存する"""
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users_list, f, ensure_ascii=False, indent=2)

# ==========================================
# 回収箱管理
# ==========================================
def load_boxes():
    """回収箱データを読み込む"""
    try:
        with open(BOXES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_boxes(boxes_list):
    """回収箱データを保存する"""
    with open(BOXES_FILE, "w", encoding="utf-8") as f:
        json.dump(boxes_list, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    # テスト実行用
    init_db()
    print("Database initialized.")