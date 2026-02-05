from app.core.parsing import redact_pii


def test_redact_email_phone():
    txt = "Email: test.user@example.com Phone: +44 7700 900123"
    out = redact_pii(txt)
    assert "REDACTED_EMAIL" in out
    assert "REDACTED_PHONE" in out
