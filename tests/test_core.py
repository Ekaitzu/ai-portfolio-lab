from ai_portfolio_lab import APP_NAME, APP_VERSION, get_app_metadata


def test_app_metadata_matches_package_constants() -> None:
    metadata = get_app_metadata()

    assert metadata.name == APP_NAME
    assert metadata.version == APP_VERSION
    assert "fastapi" in metadata.summary.lower()
    assert "next.js" in metadata.summary.lower()
    assert "web" in metadata.summary.lower()
