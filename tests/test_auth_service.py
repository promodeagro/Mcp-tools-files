from unittest.mock import MagicMock, patch
from src.services.auth_service import AuthService

@patch("src.services.auth_service.boto3")
def test_login_by_email_returns_user(mock_boto3):
    svc = AuthService()
    client = MagicMock()
    mock_boto3.client.return_value = client
    client.query.return_value = {"Items": [{"email": {"S": "x@example.com"}}]}
    assert svc.login_by_email("x@example.com").get("email") == "x@example.com"

@patch("src.services.auth_service.boto3")
def test_login_with_password_false(mock_boto3):
    svc = AuthService()
    client = MagicMock()
    mock_boto3.client.return_value = client
    client.query.return_value = {"Items": [{"email": {"S": "x"}, "password_hash": {"S": "bad"}}]}
    # bcrypt will fail check; should return None
    assert svc.login_with_password("x", "y") in (None, {})
