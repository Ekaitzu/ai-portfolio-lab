from ai_portfolio_lab.portfolio_builder import (
    ANSWER_EFFECTS,
    BUILDER_VERSION,
    RULE_SET_VERSION,
    ProfileQuestionnaire,
    build_portfolio_model,
)
from ai_portfolio_lab.portfolio_builder.decision_table import ARCHETYPES


def _questionnaire(**overrides: object) -> ProfileQuestionnaire:
    values: dict[str, object] = {
        "goal": "long_term_wealth",
        "time_horizon": "10_to_20",
        "liquidity_timing": "over_5",
        "emergency_reserve": "adequate",
        "income_stability": "stable",
        "known_expense": "not_expected",
        "loss_capacity": "uncomfortable",
        "loss_reaction": "wait",
        "experience": "basic_index_funds",
        "contribution_pattern": "monthly",
        "product_preference": "either",
        "broad_diversified_only": True,
        "exclude_thematic_sector": True,
        "crypto_preference": "no_crypto",
    }
    values.update(overrides)
    return ProfileQuestionnaire(**values)  # type: ignore[arg-type]


def _dimension(result, name: str) -> str:
    return {
        dimension.name: dimension.level for dimension in result.dimension_assessments
    }[name]


def test_every_questionnaire_answer_has_a_decision_table_effect() -> None:
    expected = {
        ("goal", value)
        for value in (
            "long_term_wealth",
            "retirement",
            "home_purchase",
            "capital_preservation",
            "future_income",
            "learning",
        )
    }
    expected |= {
        ("time_horizon", value)
        for value in ("under_2", "2_to_5", "5_to_10", "10_to_20", "over_20")
    }
    expected |= {
        ("liquidity_timing", value)
        for value in ("under_2", "2_to_5", "over_5", "unlikely")
    }
    expected |= {
        ("emergency_reserve", value)
        for value in ("none", "partial", "adequate", "strong")
    }
    expected |= {
        ("income_stability", value)
        for value in (
            "uncertain",
            "moderately_stable",
            "stable",
            "highly_stable_with_buffer",
        )
    }
    expected |= {
        ("known_expense", value)
        for value in ("required_soon", "possible", "not_expected")
    }
    expected |= {
        ("loss_capacity", value)
        for value in (
            "major_harm",
            "difficult_manageable",
            "uncomfortable",
            "manageable",
        )
    }
    expected |= {
        ("loss_reaction", value)
        for value in (
            "sell_most",
            "reduce_risk",
            "wait",
            "continue_contributions",
            "consider_adding",
        )
    }
    expected |= {
        ("experience", value)
        for value in (
            "none",
            "basic_index_funds",
            "diversified_portfolios",
            "bonds_factors_strategies",
            "advanced",
        )
    }
    expected |= {
        ("contribution_pattern", value)
        for value in ("one_time", "monthly", "irregular", "combination")
    }
    expected |= {
        ("product_preference", value)
        for value in (
            "index_mutual_funds_only",
            "ucits_etfs_only",
            "either",
            "no_preference",
        )
    }
    expected |= {
        ("crypto_preference", value)
        for value in ("no_crypto", "bitcoin_only", "bitcoin_and_ethereum")
    }

    actual = {(effect.question, effect.answer) for effect in ANSWER_EFFECTS}

    assert expected <= actual


def test_short_horizon_overrides_high_tolerance_with_blocker() -> None:
    result = build_portfolio_model(
        _questionnaire(
            time_horizon="under_2",
            loss_capacity="manageable",
            loss_reaction="consider_adding",
        )
    )

    assert result.can_apply is False
    assert result.archetype_id is None
    assert result.selected_allocation is None
    assert result.proposed_instruments == ()
    assert any(
        blocker.rule_id == "HORIZON_UNDER_2_BLOCKER"
        for blocker in result.triggered_blockers
    )


def test_long_horizon_low_tolerance_selects_lower_risk_model() -> None:
    result = build_portfolio_model(
        _questionnaire(time_horizon="over_20", loss_reaction="reduce_risk")
    )

    assert result.archetype_id == "cautious"
    assert _dimension(result, "risk_tolerance") == "low"
    assert result.can_apply is True


def test_no_reserve_and_uncertain_income_blocks_model() -> None:
    result = build_portfolio_model(
        _questionnaire(emergency_reserve="none", income_stability="uncertain")
    )

    assert result.can_apply is False
    assert any(
        blocker.rule_id == "NO_RESERVE_UNSTABLE_INCOME_BLOCKER"
        for blocker in result.triggered_blockers
    )


def test_allocations_sum_to_exactly_10000_basis_points() -> None:
    for _archetype_id in ARCHETYPES:
        result = build_portfolio_model(
            _questionnaire(
                time_horizon="over_20",
                loss_capacity="manageable",
                loss_reaction="consider_adding",
                goal="learning",
                crypto_preference="bitcoin_and_ethereum",
            )
        )
        assert result.selected_allocation is not None
        assert sum(item.weight_bps for item in result.selected_allocation) == 10_000
        assert result.builder_version == BUILDER_VERSION
        assert result.rule_set_version == RULE_SET_VERSION
        break


def test_gold_is_not_universally_included() -> None:
    broad_result = build_portfolio_model(_questionnaire(broad_diversified_only=True))
    learning_result = build_portfolio_model(
        _questionnaire(
            goal="learning",
            broad_diversified_only=False,
            exclude_thematic_sector=False,
        )
    )

    assert broad_result.selected_allocation is not None
    assert all(item.bucket != "gold" for item in broad_result.selected_allocation)
    assert learning_result.selected_allocation is not None
    assert any(item.bucket == "gold" for item in learning_result.selected_allocation)


def test_crypto_is_opt_in_and_respects_caps() -> None:
    default_result = build_portfolio_model(_questionnaire())
    crypto_result = build_portfolio_model(
        _questionnaire(
            time_horizon="over_20",
            liquidity_timing="unlikely",
            emergency_reserve="strong",
            income_stability="highly_stable_with_buffer",
            loss_capacity="manageable",
            loss_reaction="consider_adding",
            crypto_preference="bitcoin_and_ethereum",
        )
    )
    constrained_result = build_portfolio_model(
        _questionnaire(
            liquidity_timing="2_to_5",
            crypto_preference="bitcoin_and_ethereum",
        )
    )

    assert default_result.selected_allocation is not None
    assert all(
        item.bucket not in {"bitcoin", "ethereum"}
        for item in default_result.selected_allocation
    )
    assert crypto_result.selected_allocation is not None
    crypto_bps = sum(
        item.weight_bps
        for item in crypto_result.selected_allocation
        if item.bucket in {"bitcoin", "ethereum"}
    )
    assert crypto_bps == 500
    assert constrained_result.selected_allocation is not None
    assert all(
        item.bucket not in {"bitcoin", "ethereum"}
        for item in constrained_result.selected_allocation
    )


def test_instrument_selection_uses_only_exact_history_core_instruments() -> None:
    result = build_portfolio_model(_questionnaire())

    assert result.can_apply is True
    assert {candidate.instrument_id for candidate in result.proposed_instruments} == {
        "etf.vanguard.ftse_all_world.acc",
        "etf.ishares.global_aggregate_bond_eur_hedged.acc",
        "etf.ishares.euro_govt_1_3yr.dist",
    }
    assert all(
        candidate.available_for_simulation for candidate in result.proposed_instruments
    )
    assert all(candidate.exact_history for candidate in result.proposed_instruments)
    assert all(
        not candidate.instrument_id.startswith("legacy.")
        for candidate in result.proposed_instruments
    )


def test_mutual_fund_only_returns_reference_model_without_apply() -> None:
    result = build_portfolio_model(
        _questionnaire(product_preference="index_mutual_funds_only")
    )

    assert result.can_apply is False
    assert result.proposed_instruments == ()
    assert any(
        warning.rule_id == "MUTUAL_FUND_HISTORY_UNAVAILABLE"
        for warning in result.warnings
    )
    assert all(
        candidate.vehicle_type == "index_mutual_fund"
        for candidate in result.alternative_instruments
    )


def test_every_reason_has_a_named_rule_id() -> None:
    result = build_portfolio_model(_questionnaire(goal="home_purchase"))

    assert result.reasons
    assert all(reason.rule_id and reason.title for reason in result.reasons)
