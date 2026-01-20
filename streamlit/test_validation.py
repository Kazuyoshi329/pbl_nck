#!/usr/bin/env python3
"""
バリデーション機能のテストスクリプト
Validation function test script
"""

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
        if not user.get("Id") or str(user.get("Id")).strip() == "":
            errors.append(f"行{i}: NFC IDは必須です")
        if not user.get("username") or str(user.get("username")).strip() == "":
            errors.append(f"行{i}: ユーザー名は必須です")
        if not user.get("passward") or str(user.get("passward")).strip() == "":
            errors.append(f"行{i}: パスワードは必須です")
        if not user.get("user_type") or str(user.get("user_type")).strip() == "":
            errors.append(f"行{i}: 権限は必須です")

    return errors

def test_boxes_validation():
    """回収箱バリデーションのテスト"""
    print("\n=== 回収箱バリデーションテスト ===\n")

    # テストケース1: 正常なデータ
    valid_boxes = [
        {"box_id": "BOX-001", "location": "東京駅前", "status": "稼働中", "fill_level": 50}
    ]
    errors = validate_boxes(valid_boxes)
    assert len(errors) == 0, "正常なデータでエラーが発生"
    print("✅ テスト1: 正常なデータ - 合格")

    # テストケース2: box_idが空
    invalid_boxes = [
        {"box_id": "", "location": "東京駅前", "status": "稼働中", "fill_level": 50}
    ]
    errors = validate_boxes(invalid_boxes)
    assert len(errors) == 1, "box_id空エラーが検出されない"
    assert "回収箱IDは必須です" in errors[0]
    print("✅ テスト2: box_id空 - 合格")

    # テストケース3: locationが空
    invalid_boxes = [
        {"box_id": "BOX-001", "location": "", "status": "稼働中", "fill_level": 50}
    ]
    errors = validate_boxes(invalid_boxes)
    assert len(errors) == 1, "location空エラーが検出されない"
    assert "場所は必須です" in errors[0]
    print("✅ テスト3: location空 - 合格")

    # テストケース4: statusが空
    invalid_boxes = [
        {"box_id": "BOX-001", "location": "東京駅前", "status": "", "fill_level": 50}
    ]
    errors = validate_boxes(invalid_boxes)
    assert len(errors) == 1, "status空エラーが検出されない"
    assert "状態は必須です" in errors[0]
    print("✅ テスト4: status空 - 合格")

    # テストケース5: 複数のエラー
    invalid_boxes = [
        {"box_id": "", "location": "", "status": "", "fill_level": 50}
    ]
    errors = validate_boxes(invalid_boxes)
    assert len(errors) == 3, "複数エラーが検出されない"
    print("✅ テスト5: 複数フィールド空 - 合格")

    # テストケース6: fill_levelは任意（エラーにならない）
    valid_boxes = [
        {"box_id": "BOX-001", "location": "東京駅前", "status": "稼働中", "fill_level": None}
    ]
    errors = validate_boxes(valid_boxes)
    assert len(errors) == 0, "fill_level空でエラーが発生"
    print("✅ テスト6: fill_level空（任意項目） - 合格")

def test_users_validation():
    """ユーザーバリデーションのテスト"""
    print("\n=== ユーザーバリデーションテスト ===\n")

    # テストケース1: 正常なユーザーデータ
    valid_users = [
        {
            "Id": "NFC-001",
            "username": "user1",
            "passward": "pass1",
            "user_type": "user",
            "IsMember": True,
            "IsRecycling": False,
            "Points": 100
        }
    ]
    errors = validate_users(valid_users)
    assert len(errors) == 0, "正常なユーザーデータでエラーが発生"
    print("✅ テスト1: 正常なユーザーデータ - 合格")

    # テストケース2: usernameが空
    invalid_users = [
        {
            "Id": "NFC-001",
            "username": "",
            "passward": "pass1",
            "user_type": "user",
            "Points": 100
        }
    ]
    errors = validate_users(invalid_users)
    assert len(errors) >= 1, "username空エラーが検出されない"
    assert any("ユーザー名は必須です" in e for e in errors)
    print("✅ テスト2: username空 - 合格")

    # テストケース3: passwardが空
    invalid_users = [
        {
            "Id": "NFC-001",
            "username": "user1",
            "passward": "",
            "user_type": "user",
            "Points": 100
        }
    ]
    errors = validate_users(invalid_users)
    assert len(errors) >= 1, "passward空エラーが検出されない"
    assert any("パスワードは必須です" in e for e in errors)
    print("✅ テスト3: passward空 - 合格")

    # テストケース4: user_typeが空
    invalid_users = [
        {
            "Id": "NFC-001",
            "username": "user1",
            "passward": "pass1",
            "user_type": "",
            "Points": 100
        }
    ]
    errors = validate_users(invalid_users)
    assert len(errors) >= 1, "user_type空エラーが検出されない"
    assert any("権限は必須です" in e for e in errors)
    print("✅ テスト4: user_type空 - 合格")

    # テストケース5: NFC IDが空（エラー - すべてのユーザーで必須）
    invalid_users = [
        {
            "Id": "",
            "username": "user1",
            "passward": "pass1",
            "user_type": "user",
            "Points": 100
        }
    ]
    errors = validate_users(invalid_users)
    assert len(errors) == 1, "NFC ID空エラーが検出されない"
    assert "NFC IDは必須です" in errors[0]
    print("✅ テスト5: NFC ID空（すべてのユーザーで必須） - 合格")

    # テストケース6: 管理者でもNFC IDが必須
    invalid_users = [
        {
            "Id": None,
            "username": "admin",
            "passward": "admin",
            "user_type": "admin",
            "Points": None
        }
    ]
    errors = validate_users(invalid_users)
    assert len(errors) == 1, "管理者のNFC ID空エラーが検出されない"
    assert "NFC IDは必須です" in errors[0]
    print("✅ テスト6: 管理者もNFC ID必須 - 合格")

    # テストケース7: Pointsは任意（エラーにならない）
    valid_users = [
        {
            "Id": "NFC-001",
            "username": "user1",
            "passward": "pass1",
            "user_type": "user",
            "Points": None
        }
    ]
    errors = validate_users(valid_users)
    assert len(errors) == 0, "Points空でエラーが発生"
    print("✅ テスト7: Points空（任意項目） - 合格")

if __name__ == "__main__":
    print("=" * 50)
    print("バリデーション機能テスト")
    print("=" * 50)

    try:
        test_boxes_validation()
        test_users_validation()

        print("\n" + "=" * 50)
        print("✅ すべてのテストが成功しました！")
        print("=" * 50)

    except AssertionError as e:
        print(f"\n❌ テストが失敗しました: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
