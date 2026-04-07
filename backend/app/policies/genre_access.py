from fastapi import HTTPException, status

ADULT_GENRES = frozenset({"gore", "erotic"})
MIN_AGE_ADULT_GENRES = 16


def ensure_user_may_use_genre(*, genre: str, user_age: int) -> None:
    if genre in ADULT_GENRES and user_age < MIN_AGE_ADULT_GENRES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Gore and erotic genres are only available to users aged 16 and over.",
        )
