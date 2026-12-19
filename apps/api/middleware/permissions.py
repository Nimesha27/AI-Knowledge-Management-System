from fastapi import HTTPException


def require_role(current_user: dict, allowed_roles: list[str]):
    user_role = current_user.get("role")

    if user_role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to perform this action.",
        )

    return True
