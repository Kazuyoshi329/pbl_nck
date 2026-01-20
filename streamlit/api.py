from typing import Optional
from fastapi import FastAPI, HTTPException
from db import load_users, save_users, load_boxes, save_boxes

app = FastAPI(title="Recycle System API")

# ---------------------------------------------------------
# 機能 1: NFC IDによるユーザー情報取得 (GET)
# URL例: http://127.0.0.1:8000/api/get_user?nfc_id=046579A6722681
# ---------------------------------------------------------
@app.get("/api/get_user")
def get_user_by_nfc(nfc_id: str):
    users = load_users()
    # NFC IDに一致するユーザーを検索
    user = next((u for u in users if u.get("Id") == nfc_id), None)

    if user is None:
        raise HTTPException(status_code=404, detail="NFC ID not bound to any user")

    return {
        "status": "success",
        "username": user["username"],
        "user_type": user["user_type"],
        "IsMember": user["IsMember"],
        "IsRecycling": user["IsRecycling"],
        "Points": user["Points"]
    }

# ---------------------------------------------------------
# 機能 2: ユーザー名の指定によるポイント更新 (GET)
# ※ 本来はPOSTメソッドが推奨されますが、IoT機器の仕様に合わせてGETを使用
# URL例: http://127.0.0.1:8000/api/add_points?username=user1&points=10
# ---------------------------------------------------------
@app.get("/api/add_points")
def update_user_points(username: str, points: int):
    users = load_users()

    # ユーザーを検索
    user = next((u for u in users if u["username"] == username), None)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    # ポイントを更新（既存のポイントを上書き）
    user["Points"] = points

    # ファイルへ保存
    save_users(users)

    return {
        "status": "success",
        "message": f"Updated points for {username} to {points}",
        "current_points": points
    }

# ---------------------------------------------------------
# 機能 3: 回収箱ステータスの取得 (GET)
# URL: /api/get_box?box_id=BOX-001
# ---------------------------------------------------------
@app.get("/api/get_box")
def get_box_info(box_id: str):
    boxes = load_boxes()
    box = next((b for b in boxes if b["box_id"] == box_id), None)

    if box is None:
        raise HTTPException(status_code=404, detail="Box ID not found")

    return {
        "status": "success",
        "box_id": box["box_id"],
        "location": box["location"],
        "box_status": box["status"],
        "fill_level": box["fill_level"]
    }

# ---------------------------------------------------------
# 機能 4: 回収箱ステータスの更新 (GET)
# URL例: /api/update_box?box_id=BOX-001&fill_level=80&status=満杯
# ---------------------------------------------------------
@app.get("/api/update_box")
def update_box_status(
        box_id: str,
        location: Optional[str] = None,
        status: Optional[str] = None,
        fill_level: Optional[int] = None
):
    boxes = load_boxes()

    # 回収箱を検索
    box = next((b for b in boxes if b["box_id"] == box_id), None)

    if box is None:
        raise HTTPException(status_code=404, detail="Box ID not found")

    # パラメータが指定されている場合のみ更新
    if location is not None:
        box["location"] = location
    if status is not None:
        box["status"] = status
    if fill_level is not None:
        box["fill_level"] = fill_level

    # ★重要: 変更をファイルに保存
    save_boxes(boxes)

    return {"status": "success", "message": f"Box {box_id} updated"}

if __name__ == "__main__":
    import uvicorn
    print("Starting API Server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)