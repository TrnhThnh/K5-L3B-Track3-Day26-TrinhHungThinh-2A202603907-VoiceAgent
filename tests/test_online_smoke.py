from types import SimpleNamespace

from scripts.online_smoke import safe_error


def test_api_error_redacts_credentials_and_account_key_url():
    exc = SimpleNamespace(
        status_code=402,
        code="402",
        message="key=private-test-secret https://openrouter.ai/workspaces/test/keys/private-id",
    )
    result = safe_error(exc, SimpleNamespace(api_keys={"openrouter": "private-test-secret"}))
    assert result["status_code"] == 402
    assert "private-test-secret" not in str(result)
    assert "private-id" not in str(result)
    assert "https://openrouter.ai/keys" in result["message"]
