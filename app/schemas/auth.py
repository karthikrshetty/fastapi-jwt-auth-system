from pydantic import BaseModel, Field


class APIKeyLoginRequest(BaseModel):
    """
    Optional schema if you want to accept API key in request body
    instead of header.
    """
    api_key: str = Field(..., min_length=10)


class RefreshTokenRequest(BaseModel):
    """
    Used when client wants to refresh access token.
    """
    refresh_token: str


class RefreshTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterClientRequest(BaseModel):
    """
    If you later build client registration endpoint.
    """
    name: str
    api_key: str
    role: str