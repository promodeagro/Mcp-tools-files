from typing import Any, Dict, List, Optional
import os
import boto3
from boto3.dynamodb.types import TypeDeserializer


class NotificationsService:
    def __init__(self) -> None:
        region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "ap-south-1"))
        self.ddb = boto3.client("dynamodb", region_name=region)
        self.deserializer = TypeDeserializer()
        self.notifications_table = os.getenv("NOTIFICATIONS_TABLE", "dev-promodeagro-admin-notificationsTable")

    def _unmarshal(self, item: Dict[str, Any]) -> Dict[str, Any]:
        return {k: self.deserializer.deserialize(v) for k, v in item.items()}

    def list_notifications(self, user_id: Optional[str], limit: int = 50) -> List[Dict[str, Any]]:
        try:
            if user_id:
                resp = self.ddb.query(
                    TableName=self.notifications_table,
                    IndexName="user_id-index",
                    KeyConditionExpression="#u = :uid",
                    ExpressionAttributeNames={"#u": "user_id"},
                    ExpressionAttributeValues={":uid": {"S": user_id}},
                    Limit=limit,
                    ScanIndexForward=False,
                )
                items = resp.get("Items", [])
            else:
                resp = self.ddb.scan(TableName=self.notifications_table, Limit=limit)
                items = resp.get("Items", [])
            return [self._unmarshal(i) for i in items]
        except self.ddb.exceptions.ResourceNotFoundException:
            return []
