from typing import Any, Dict
from src.services.notifications_service import NotificationsService

_notifications = NotificationsService()

def notifications_list(args: Dict[str, Any]) -> Dict[str, Any]:
    user_id = args.get("user_id")
    limit = int(args.get("limit", 50))
    return {"items": _notifications.list_notifications(user_id=user_id, limit=limit)}
