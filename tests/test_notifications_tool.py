from unittest.mock import patch
from src.tools.notifications_tool import notifications_list

@patch("src.tools.notifications_tool.NotificationsService")
def test_notifications_list(mock_svc):
    mock_svc.return_value.list_notifications.return_value = []
    res = notifications_list({"limit": 1})
    assert "items" in res
