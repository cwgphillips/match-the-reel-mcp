from match_the_reel_mcp.config import Settings


def test_settings_defaults() -> None:
    """
    Test that settings have expected default values.
    """
    settings = Settings()
    assert settings.PORT == 8000  # noqa: PLR2004
    assert settings.FIREBASE_PROJECT_ID == "match-the-reel"
    assert settings.OAUTH_CODE_EXPIRE_SECONDS == 600  # noqa: PLR2004
