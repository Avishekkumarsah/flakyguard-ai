def validate_email(email: str) -> bool:
    if "@" in email and "." in email:
        return True
    return False
