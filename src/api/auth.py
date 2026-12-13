"""Check an Entra ID access token. Nothing is stored; the token is only read."""

import logging
from typing import Protocol

import jwt
from jwt import PyJWKClient

log = logging.getLogger("api.auth")


class AuthError(Exception):
    """The token is missing, expired, for another tenant or audience, or not signed by Entra."""


class TokenChecker(Protocol):
    def check(self, token: str) -> str:
        """Return the caller's object ID, or raise AuthError."""


class EntraTokenChecker:
    def __init__(self, tenant_id: str, audience: str) -> None:
        self.tenant_id = tenant_id
        bare = audience.removeprefix("api://")
        self.audiences = [bare, f"api://{bare}"]
        # Tokens from `az login` are version 1; version 2 tokens use the second issuer.
        self.issuers = [
            f"https://sts.windows.net/{tenant_id}/",
            f"https://login.microsoftonline.com/{tenant_id}/v2.0",
        ]
        self._jwks = PyJWKClient(
            f"https://login.microsoftonline.com/{tenant_id}/discovery/v2.0/keys", cache_keys=True
        )

    def check(self, token: str) -> str:
        try:
            key = self._jwks.get_signing_key_from_jwt(token).key
            claims = jwt.decode(
                token,
                key,
                algorithms=["RS256"],
                audience=self.audiences,
                issuer=self.issuers,
                options={"require": ["exp", "iss", "aud"]},
                leeway=60,
            )
        except jwt.PyJWTError as problem:
            log.info("token refused: %s", type(problem).__name__)
            raise AuthError(type(problem).__name__) from problem
        if claims.get("tid") != self.tenant_id:
            raise AuthError("wrong tenant")
        oid = claims.get("oid")
        if not oid:
            raise AuthError("no object id")
        return str(oid)
