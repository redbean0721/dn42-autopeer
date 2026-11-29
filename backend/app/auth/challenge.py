import secrets

_PREFIX = "dn42-autopeer"


def new_challenge(asn: int) -> str:
    return f"{_PREFIX}:AS{asn}:{secrets.token_hex(16)}"
