from typing import Any, Dict, Optional
import os
import bcrypt
import boto3
from boto3.dynamodb.types import TypeDeserializer


class AuthService:
    def __init__(self) -> None:
        region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "ap-south-1"))
        self._region = region
        self.deserializer = TypeDeserializer()
        self.users_table = os.getenv("USERS_TABLE", "dev-promodeagro-admin-promodeagroUsers")

    def _unmarshal(self, item: Dict[str, Any]) -> Dict[str, Any]:
        return {k: self.deserializer.deserialize(v) for k, v in item.items()}

    def _client(self):
        return boto3.client("dynamodb", region_name=self._region)

    def login_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        try:
            resp = self._client().query(
                TableName=self.users_table,
                IndexName="emailIndex",
                KeyConditionExpression="#e = :email",
                ExpressionAttributeNames={"#e": "email"},
                ExpressionAttributeValues={":email": {"S": email}},
                Limit=1,
            )
            items = resp.get("Items", [])
            return self._unmarshal(items[0]) if items else None
        except Exception:
            return None

    def login_with_password(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        user = self.login_by_email(email)
        if not user:
            return None
        password_hash = user.get("passwordHash") or user.get("password_hash")
        if not password_hash or not isinstance(password_hash, str):
            return None
        try:
            ok = bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except Exception:
            ok = False
        return user if ok else None
