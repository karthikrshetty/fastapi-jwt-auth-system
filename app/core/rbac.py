from fastapi import HTTPException, Depends


def require_role(required_role: str):
    def checker(current_user=Depends(lambda: None)):
        if current_user.role != required_role:
            raise HTTPException(status_code=403, detail="Forbidden")
        return current_user
    return checker