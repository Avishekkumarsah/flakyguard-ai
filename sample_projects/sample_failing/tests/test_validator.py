from validator import validate_email

def test_failing_email_format():
    # Intentionally asserts incorrect outcome to produce consistent failure across all runs
    res = validate_email("invalid-email")
    assert res is True, "AssertionError: Expected validate_email('invalid-email') to return True, but returned False."
