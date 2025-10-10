from typing import Any, Dict, List, Optional
import os
import boto3
from boto3.dynamodb.types import TypeDeserializer


class OrdersService:
    def __init__(self) -> None:
        region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "ap-south-1"))
        self._region = region
        self.deserializer = TypeDeserializer()
        self.orders_table = os.getenv("ORDERS_TABLE", "dev-promodeagro-admin-OrdersTable")

    def _unmarshal(self, item: Dict[str, Any]) -> Dict[str, Any]:
        return {k: self.deserializer.deserialize(v) for k, v in item.items()}

    def _client(self):
        return boto3.client("dynamodb", region_name=self._region)

    def list_orders_by_status(self, status: str, limit: int = 50) -> List[Dict[str, Any]]:
        resp = self._client().query(
            TableName=self.orders_table,
            IndexName="statusCreatedAtIndex",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": {"S": status}},
            ScanIndexForward=False,
            Limit=limit,
        )
        return [self._unmarshal(i) for i in resp.get("Items", [])]

    def query_orders_page(self, status: str, limit: int = 20, eks: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        kwargs: Dict[str, Any] = {
            "TableName": self.orders_table,
            "IndexName": "statusCreatedAtIndex",
            "KeyConditionExpression": "#s = :status",
            "ExpressionAttributeNames": {"#s": "status"},
            "ExpressionAttributeValues": {":status": {"S": status}},
            "ScanIndexForward": False,
            "Limit": limit,
        }
        if eks:
            kwargs["ExclusiveStartKey"] = eks
        resp = self._client().query(**kwargs)
        items = [self._unmarshal(i) for i in resp.get("Items", [])]
        return {"items": items, "last_key": resp.get("LastEvaluatedKey")}

    def list_all_orders_by_status(self, status: str) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        eks = None
        while True:
            kwargs = {
                "TableName": self.orders_table,
                "IndexName": "statusCreatedAtIndex",
                "KeyConditionExpression": "#s = :status",
                "ExpressionAttributeNames": {"#s": "status"},
                "ExpressionAttributeValues": {":status": {"S": status}},
                "ScanIndexForward": False,
            }
            if eks:
                kwargs["ExclusiveStartKey"] = eks
            resp = self._client().query(**kwargs)
            items.extend([self._unmarshal(i) for i in resp.get("Items", [])])
            eks = resp.get("LastEvaluatedKey")
            if not eks:
                break
        return items

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        resp = self._client().get_item(TableName=self.orders_table, Key={"id": {"S": order_id}})
        item = resp.get("Item")
        return self._unmarshal(item) if item else None

    def count_orders_by_status(self, status: str) -> int:
        resp = self._client().query(
            TableName=self.orders_table,
            IndexName="statusCreatedAtIndex",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": {"S": status}},
            Select="COUNT",
        )
        return int(resp.get("Count", 0))

    def complete_order(self, order_id: str, packed_by: str, photo_url: str, video_url: str) -> Dict[str, Any]:
        from datetime import datetime, timezone
        packed_at = datetime.now(timezone.utc).isoformat()
        expr_parts = ["#st = :packed", "packed_by = :pb", "packed_at = :pt", "media_photo_url = :ph", "media_video_url = :vd"]
        names = {"#st": "status"}
        values: Dict[str, Any] = {
            ":packed": {"S": "packed"},
            ":pb": {"S": packed_by},
            ":pt": {"S": packed_at},
            ":ph": {"S": photo_url},
            ":vd": {"S": video_url},
        }
        self._client().update_item(
            TableName=self.orders_table,
            Key={"id": {"S": order_id}},
            UpdateExpression="SET " + ", ".join(expr_parts),
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=values,
        )
        return self.get_order(order_id) or {"id": order_id, "status": "packed", "packed_by": packed_by, "packed_at": packed_at}

    def complete_all_unpacked(self, packed_by: str, photo_url: str, video_url: str, max_items: int = 100) -> Dict[str, Any]:
        resp = self._client().query(
            TableName=self.orders_table,
            IndexName="statusCreatedAtIndex",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": {"S": "unpacked"}},
            ScanIndexForward=False,
            Limit=max_items,
        )
        items = resp.get("Items", [])
        ids = [i.get("id", {}).get("S") for i in items if i.get("id", {}).get("S")]
        updated: List[str] = []
        errors: List[str] = []
        for oid in ids:
            try:
                self.complete_order(oid, packed_by, photo_url, video_url)
                updated.append(oid)
            except Exception:
                errors.append(oid)
        return {"attempted": len(ids), "updated": len(updated), "failed": len(errors), "updated_ids": updated, "failed_ids": errors}

    def update_order_items(self, order_id: str, items: List[Dict[str, Any]], summary: Dict[str, Any]) -> Dict[str, Any]:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).isoformat()
        self._client().update_item(
            TableName=self.orders_table,
            Key={"id": {"S": order_id}},
            UpdateExpression="SET #it = :it, #ps = :ps, #ua = :ua",
            ExpressionAttributeNames={
                "#it": "items",
                "#ps": "packing_summary",
                "#ua": "updatedAt",
            },
            ExpressionAttributeValues={
                ":it": {"L": [self._marshal_attr(v) for v in items]},
                ":ps": {"M": {k: self._marshal_attr(v) for k, v in summary.items()}},
                ":ua": {"S": now},
            },
        )
        return self.get_order(order_id) or {"id": order_id}

    def _marshal_attr(self, value: Any) -> Dict[str, Any]:
        if value is None:
            return {"NULL": True}
        if isinstance(value, bool):
            return {"BOOL": value}
        if isinstance(value, (int, float)):
            return {"N": str(value)}
        if isinstance(value, str):
            return {"S": value}
        if isinstance(value, list):
            return {"L": [self._marshal_attr(v) for v in value]}
        if isinstance(value, dict):
            return {"M": {k: self._marshal_attr(v) for k, v in value.items()}}
        return {"S": str(value)}
