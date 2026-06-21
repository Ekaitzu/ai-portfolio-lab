from ai_portfolio_lab.domain.assets import (
    DEFAULT_ASSET_CATALOG,
    DEFAULT_ASSETS,
    get_default_asset_infos,
)


def test_default_asset_catalog_contains_required_assets() -> None:
    assert set(DEFAULT_ASSETS) == {
        "SPY",
        "QQQ",
        "GLD",
        "TLT",
        "SHY",
        "BTC-USD",
        "ETH-USD",
    }
    assert set(DEFAULT_ASSETS).issubset(DEFAULT_ASSET_CATALOG)


def test_default_asset_infos_include_friendly_metadata() -> None:
    infos = {info.symbol: info for info in get_default_asset_infos()}

    spy = infos["SPY"]
    assert spy.friendly_name == "Large US companies"
    assert spy.asset_class == "equity"
    assert spy.region == "US"
    assert spy.style == "broad market"
    assert spy.purpose == "US equities"
    assert "large American companies" in spy.description
    assert "Approximate risk" in spy.risk_label
