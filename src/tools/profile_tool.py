from typing import Any, Dict
from src.services.profile_service import ProfileService

_profile = ProfileService()

def profile_get_packer(args: Dict[str, Any]) -> Dict[str, Any]:
    packer_id = str(args.get("packer_id", ""))
    return {"packer": _profile.get_packer(packer_id)}

def profile_update_packer(args: Dict[str, Any]) -> Dict[str, Any]:
    packer_id = str(args.get("packer_id", ""))
    username = args.get("username")
    email = args.get("email")
    return {"packer": _profile.update_packer(packer_id, username, email)}


# Aliases aligned to CLI
def profile_get_by_id(args: Dict[str, Any]) -> Dict[str, Any]:
    return profile_get_packer(args)

def profile_update(args: Dict[str, Any]) -> Dict[str, Any]:
    return profile_update_packer(args)
