from typing import Any, Dict
from src.services.auth_service import AuthService

def auth_login_by_email(args: Dict[str, Any]) -> Dict[str, Any]:
    email = str(args.get("email", ""))
    user = AuthService().login_by_email(email)
    return {"user": user or {}}

def auth_login_with_password(args: Dict[str, Any]) -> Dict[str, Any]:
    email = str(args.get("email", ""))
    password = str(args.get("password", ""))
    user = AuthService().login_with_password(email, password)
    return {"user": user or {}}
