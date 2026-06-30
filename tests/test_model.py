
import pytest
from pydantic import ValidationError
from src.user_model import UserModel


# user_modelを使ったテストSUCCESSパターン確認
def test_user_model_success():
    user = UserModel(id=2, name="hidenari", email="h@example.com", age=28)
    assert user.id == 2
    assert user.name == "hidenari"
    assert user.email == "h@example.com"
    assert user.age == 28


# ageのvalidation確認
def test_user_model_invalid_age():
    with pytest.raises(ValidationError):
        user_model = UserModel(id=1, name="kurata", email="k@example.com", age=-5)

# ageのvalidation確認(詳細)
def test_user_model_invalid_age_detail():
    with pytest.raises(ValidationError, match="Input should be less"):
        user_model = UserModel(id=3, name="hidekura", email="kh@example.com", age=150)

# ageのvalidation確認  0未満、121以上、全部まとめて一撃で「エラーになるよね？」と検証できる
@pytest.mark.parametrize("invalid_age", [-1, -100, 121, 999])
def test_user_model_invalid_ages(invalid_age):
    with pytest.raises(ValidationError):
        user_model = UserModel(id=1, name="Kurata", email="k@example.com", age=invalid_age)


# emailの形式が合ってるか検証 「@」を含むか
def test_user_model_invalid_email():
    with pytest.raises(ValidationError, match="email"):
        user_model = UserModel(id=4, name="kurahide7", email="khexamplecom", age=77)

# emailの検証 「corporate.com」を未成年が使っていないか
def test_user_model_invalid_email_underage():
    with pytest.raises(ValidationError):
        user_model = UserModel(id=5, name="hidekura77", email="@corporate.com", age=11)





