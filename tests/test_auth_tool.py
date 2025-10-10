from unittest.mock import patch
from src.tools.auth_tool import auth_login_by_email, auth_login_with_password

@patch("src.tools.auth_tool.AuthService")
def test_auth_login_by_email(mock_service):
    mock_service.return_value.login_by_email.return_value = {"email": "x"}
    res = auth_login_by_email({"email": "x"})
    assert res["user"]["email"] == "x"

@patch("src.tools.auth_tool.AuthService")
def test_auth_login_with_password(mock_service):
    mock_service.return_value.login_with_password.return_value = {"email": "x"}
    res = auth_login_with_password({"email": "x", "password": "y"})
    assert "user" in res
