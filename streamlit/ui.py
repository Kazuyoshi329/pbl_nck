import streamlit as st
import datetime
import time
import requests
import pandas as pd
import extra_streamlit_components as stx
from streamlit_autorefresh import st_autorefresh

# dbモジュールから関数をインポート
from db import init_db, load_users, save_users, load_boxes, save_boxes


# ==========================================
# 1. ログインページ
# ==========================================
def login_page(cookie_manager):
    st.title("♻️ リサイクル回収システム")
    st.header("ログイン")

    with st.form("login_form"):
        username = st.text_input("ユーザー名")
        password = st.text_input("パスワード", type="password")
        submitted = st.form_submit_button("ログイン")

        if submitted:
            users_dict = load_users()
            # ユーザー名とパスワードの検証
            user = next((u for u in users_dict.values() if u.get("username") == username and u.get("password") == password), None)

            if user:
                # 1. Session Stateの設定 (現在のセッションのみ有効)
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.session_state["user_type"] = user.get("user_type", "user")

                # 2. Cookieの設定 (ブラウザ更新後も有効) - 有効期限: 1日
                # 本番環境では暗号化されたトークンの使用を推奨
                cookie_manager.set("user_token", username, key="set_auth_token",
                                   expires_at=datetime.datetime.now() + datetime.timedelta(days=1))

                st.success("ログイン成功！")
                time.sleep(0.5)  # Cookie書き込み待ち
                st.rerun()
            else:
                st.error("ユーザー名またはパスワードが間違っています")


# ==========================================
# 2. ユーザーダッシュボード (自動更新あり)
# ==========================================
def user_dashboard():
    # サイドバーで自動更新の切り替え (デフォルト: ON, 2秒間隔)
    if st.sidebar.checkbox("自動更新", value=True, key="user_refresh_toggle"):
        st_autorefresh(interval=2000, limit=None, key="user_dashboard_refresh")

    st.title(f"マイページ ({st.session_state['username']})")
    users_dict = load_users()

    current_user = next((u for u in users_dict.values() if u.get("username") == st.session_state["username"]), None)

    if not current_user:
        st.error("ユーザーデータが見つかりません")
        return

    # --- ポイント & NFC状態表示 ---
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("現在のポイント", f"{current_user.get('Points', 0)} pt")
    with col2:
        st.metric("連携済みNFCカード", current_user.get('Id') or "未連携")
    with col3:
        st.metric("利用状況", "⭕" if current_user.get('IsRecycling') else "❌")

    # --- NFCカード連携 ---
    # st.subheader("💳 NFCカード連携")
    # new_nfc = st.text_input("新しいNFCカードIDを入力", placeholder="例: 046579A6722681")
    # if st.button("紐付けを更新"):
    #     current_user["Id"] = new_nfc if new_nfc else None
    #     save_users(users_dict)
    #     st.success("NFCカード情報を更新しました！")
    #     st.rerun()

    st.divider()


# ==========================================
# 3. 管理者ダッシュボード (自動更新あり)
# ==========================================
def admin_dashboard():
    # 自動更新 (デフォルト: OFF, 5秒間隔)
    # 編集中のリフレッシュを防ぐためデフォルトはOFF推奨
    if st.sidebar.checkbox("自動更新 (Auto Refresh)", value=False, key="admin_refresh_toggle"):
        st_autorefresh(interval=5000, limit=None, key="admin_dashboard_refresh")

    st.title("🔧 管理者ダッシュボード")

    # データ読み込み
    users_dict = load_users()
    boxes = load_boxes()

    # バリデーション関数
    def validate_boxes(boxes_data):
        """回収箱データのバリデーション"""
        errors = []
        for i, box in enumerate(boxes_data, 1):
            if not box.get("box_id") or str(box.get("box_id")).strip() == "":
                errors.append(f"行{i}: 回収箱IDは必須です")
            if not box.get("location") or str(box.get("location")).strip() == "":
                errors.append(f"行{i}: 場所は必須です")
            if not box.get("status") or str(box.get("status")).strip() == "":
                errors.append(f"行{i}: 状態は必須です")
        return errors

    def validate_users(users_data):
        """ユーザーデータのバリデーション"""
        errors = []
        for i, user in enumerate(users_data, 1):
            # Admin用户不需要NFC ID，只有普通用户需要
            if user.get("user_type") == "user":
                if not user.get("Id") or str(user.get("Id")).strip() == "":
                    errors.append(f"行{i}: 普通ユーザーのNFC IDは必須です")

            if not user.get("username") or str(user.get("username")).strip() == "":
                errors.append(f"行{i}: ユーザー名は必須です")
            if not user.get("password") or str(user.get("password")).strip() == "":
                errors.append(f"行{i}: パスワードは必須です")
            if not user.get("user_type") or str(user.get("user_type")).strip() == "":
                errors.append(f"行{i}: 権限は必須です")

        return errors

    # --- 統計表示 ---
    col1, col2 = st.columns(2)
    user_count = len([u for u in users_dict.values() if u.get("user_type") == "user"])
    col1.metric("総ユーザー数", user_count)
    col2.metric("設置回収箱数", len(boxes))

    st.divider()

    # --- 1. 回収箱管理 ---
    st.subheader("📦 回収箱ステータス管理")
    edited_boxes = st.data_editor(
        boxes,
        column_config={
            "box_id": st.column_config.TextColumn("回収箱ID", default=""),
            "location": st.column_config.TextColumn("場所", default=""),
            "status": st.column_config.SelectboxColumn(
                "状態", options=["稼働中", "メンテナンス中", "停止中"], default="稼働中"
            )
        },
        num_rows="dynamic",
        use_container_width=True,
        key="box_editor"
    )

    if st.button("回収箱の変更を保存", type="primary"):
        # バリデーション実行
        errors = validate_boxes(edited_boxes)

        if errors:
            # エラーがある場合は表示して保存しない
            st.error("❌ 保存できません。以下のエラーを修正してください：")
            for error in errors:
                st.error(f"  • {error}")
        else:
            save_boxes(edited_boxes)
            st.success("✅ 回収箱データを更新しました")

    st.divider()

    # --- 2. ユーザー管理 ---
    st.subheader("👥 ユーザー管理")
    st.write("📋 **ユーザー一覧・編集** (セルをダブルクリックして編集 / 行を選択して削除)")
    user_list_for_edit = list(users_dict.values())

    edited_users_list = st.data_editor(
        user_list_for_edit,
        column_config={
            "Id": st.column_config.TextColumn("NFC ID"),
            "username": st.column_config.TextColumn("ユーザー名"),
            "password": st.column_config.TextColumn("パスワード"),
            "user_type": st.column_config.SelectboxColumn("権限", options=["user", "admin"]),
            "IsMember": st.column_config.CheckboxColumn("会員"),
            "IsRecycling": st.column_config.CheckboxColumn("使用中"),
            "Points": st.column_config.NumberColumn("ポイント", min_value=0),
        },
        num_rows="dynamic",
        use_container_width=True,
        key="user_editor"
    )

    import math

    if st.button("ユーザー情報の変更を保存", type="primary"):
        new_users_dict = {}
        for u in edited_users_list:
            nfc_id = u.get("Id")
            if nfc_id:
                # 数値のクリーンアップ (NaN対策)
                if u.get("Points") is None or (isinstance(u["Points"], float) and math.isnan(u["Points"])):
                    u["Points"] = 0
                new_users_dict[str(nfc_id)] = u
        
        save_users(new_users_dict)
        st.success("保存完了")
        st.rerun()


def fetch_sensor_data(device_name):
    # ポート5000のプロキシを指定
    url = "http://localhost:5000/api/v1/device/sensor/value"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        if not data or not isinstance(data, list):
            return None

        # JSONをDataFrameに変換
        df = pd.DataFrame(data)
        
        # もし数値がそのまま入っている場合も考慮して、安全に抽出します
        def extract_value(x):
            if isinstance(x, list) and len(x) > 0:
                return x[0]
            return x

        df['value'] = df['values'].apply(extract_value)
        
        # 時間列の変換
        df['time'] = pd.to_datetime(df['time'])
        
        # デバッグ用：ターミナルに取得した数値（距離）を表示
        # print(f"DEBUG: 最新の測距値 = {df['value'].iloc[-1]}")
        
        return df[['time', 'value']]
    except Exception as e:
        # print(f"ERROR: {e}")
        return None

def sensor_analytics_page():
    """センサーデータ曲線を表示する専用ページ"""
    st.title("📈 センサーデータ履歴分析")

    # 自動更新設定（5秒ごと）
    st_autorefresh(interval=3500, key="sensor_refresh")

    # 表示したいデバイス名のリスト
    device_list = ["old"]  # 必要に応じて追加

    selected_device = st.selectbox("表示するセンサーを選択", device_list)

    if selected_device:
        df = fetch_sensor_data(selected_device)

        if df is not None and not df.empty:
            # 最新値の表示
            latest_val = df['value'].iloc[-1]
            st.metric(label=f"{selected_device} の最新値", value=f"{latest_val}")

            # グラフの表示
            st.subheader(f"距離測定データ: {selected_device}")
            # タイムスタンプをインデックスに設定してチャート描画
            chart_data = df.set_index('time')
            st.line_chart(chart_data['value'], use_container_width=True)

            # データテーブルの表示（任意）
            with st.expander("詳細データを確認"):
                st.dataframe(df.sort_values(by='time', ascending=False))
        else:
            st.warning(f"デバイス '{selected_device}' のデータが見つかりません。")

    if st.button("ダッシュボードに戻る"):
        st.session_state["current_page"] = "dashboard"
        st.rerun()

# ==========================================
# メイン処理
# ==========================================
def main():
    st.set_page_config(page_title="Recycle System", layout="wide")
    init_db()  # データベース初期化

    # Cookieマネージャーの初期化
    cookie_manager = stx.CookieManager(key="auth_cookie_manager")

    # セッションステート初期化
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = None
        st.session_state["user_type"] = None

    # ログアウト直後フラグ
    if "logout_clicked" not in st.session_state:
        st.session_state["logout_clicked"] = False

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "dashboard"

    # 自動ログインロジック
    if not st.session_state["logged_in"] and not st.session_state["logout_clicked"]:
        auth_token = cookie_manager.get(cookie="user_token")

        if auth_token:
            users_dict = load_users()
            user = next((u for u in users_dict.values() if u.get("username") == auth_token), None)

            if user is not None:
                st.session_state["logged_in"] = True
                st.session_state["username"] = auth_token
                st.session_state["user_type"] = user["user_type"]
                st.rerun()
            else:
                # ユーザーが存在しない場合（削除された等）、無効なCookieを削除
                cookie_manager.delete("user_token")

    # フラグのリセット
    if st.session_state["logout_clicked"]:
        st.session_state["logout_clicked"] = False

    # --- 画面ルーティング ---
    if st.session_state["logged_in"]:
        with st.sidebar:
            st.write(f"👤 **{st.session_state['username']}**")
            # ページ切り替えメニュー
            if st.button("📊 センサー分析ページ"):
                st.session_state["current_page"] = "analytics"
            if st.button("🏠 ダッシュボード"):
                st.session_state["current_page"] = "dashboard"
            if st.button("ログアウト (Logout)"):
                # 1. Cookie削除
                cookie_manager.delete("user_token")
                # 2. セッションクリア
                st.session_state["logged_in"] = False
                st.session_state["user_type"] = None
                st.session_state["username"] = None
                # 3. 自動再ログイン防止フラグ
                st.session_state["logout_clicked"] = True

                st.success("ログアウトしました")
                time.sleep(0.5)
                st.rerun()

        # 権限によるダッシュボードの切り替え
        if st.session_state["current_page"] == "analytics":
            sensor_analytics_page()
        else:
            if st.session_state["user_type"] == "admin":
                admin_dashboard()
            else:
                user_dashboard()
    else:
        login_page(cookie_manager)


if __name__ == "__main__":
    main()
