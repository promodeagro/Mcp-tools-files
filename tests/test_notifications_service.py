from unittest.mock import MagicMock, patch
from src.services.notifications_service import NotificationsService

@patch("src.services.notifications_service.boto3")
def test_list_notifications_returns_list(mock_boto3):
    svc = NotificationsService()
    client = MagicMock()
    mock_boto3.client.return_value = client
    client.scan.return_value = {"Items": []}
    assert isinstance(svc.list_notifications(None, 5), list)
