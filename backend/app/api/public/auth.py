import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, Field

from app.auth import methods
from app.auth.challenge import new_challenge
from app.auth.methods import MethodType
from app.db import SessionDep

router = APIRouter(prefix="/auth", tags=["auth"])


class AuthMethod(BaseModel):
    type: MethodType
    value: str
    key: str | None = None


class MntAuthMethods(BaseModel):
    mnt: str
    methods: list[AuthMethod]


class AuthMethodsResponse(BaseModel):
    asn: int
    name: str | None
    mnts: list[MntAuthMethods]


@router.get("/asns/{asn}/methods")
async def list_auth_methods(
    session: SessionDep,
    asn: Annotated[int, Path(ge=0, le=4294967295)],
) -> AuthMethodsResponse:
    result = await methods.list_methods(session, asn)
    if result is None:
        raise HTTPException(status_code=404, detail="ASN not found")
    return AuthMethodsResponse(
        asn=result.asn,
        name=result.name,
        mnts=[
            MntAuthMethods(
                mnt=g.mnt,
                methods=[AuthMethod(type=m.type, value=m.value, key=m.key) for m in g.methods],
            )
            for g in result.mnts
        ],
    )


class ChallengeRequest(BaseModel):
    asn: int = Field(ge=0, le=4294967295)
    mnt: str = Field(min_length=1, max_length=255)
    type: MethodType
    value: str = Field(min_length=1, max_length=255)


class ChallengeResponse(BaseModel):
    id: uuid.UUID
    asn: int
    mnt: str
    type: MethodType
    value: str
    challenge: str | None
    expires_at: datetime


@router.post("/challenges", status_code=201)
async def create_challenge(body: ChallengeRequest) -> ChallengeResponse:
    return ChallengeResponse(
        id=uuid.uuid4(),
        asn=body.asn,
        mnt=body.mnt,
        type=body.type,
        value=body.value,
        challenge=None if body.type == "email" else new_challenge(body.asn),
        expires_at=datetime.now(UTC) + timedelta(minutes=10),
    )
