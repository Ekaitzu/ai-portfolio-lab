"""Instrument catalog endpoints."""

from fastapi import APIRouter, Query

from ai_portfolio_lab.domain import (
    EXPOSURE_BY_ID,
    INSTRUMENT_BY_ID,
    INSTRUMENTS,
    LISTINGS_BY_INSTRUMENT_ID,
)
from backend.api.errors import UnknownInstrumentError, bad_request_from_exception
from backend.api.schemas.common import InstrumentInfoResponse, InstrumentsResponse
from backend.api.serializers import instrument_to_response

router = APIRouter(tags=["instruments"])


@router.get("/instruments", response_model=InstrumentsResponse)
def list_instruments(
    vehicle_type: str | None = None,
    asset_class: str | None = None,
    exposure: str | None = None,
    core: bool | None = None,
    available_for_simulation: bool | None = None,
    benchmark_eligible: bool | None = None,
    defensive_eligible: bool | None = None,
    provider: str | None = None,
    region: str | None = None,
    query: str | None = Query(default=None, alias="q"),
) -> InstrumentsResponse:
    """Return catalog instruments with simple optional filters."""
    instruments = list(INSTRUMENTS)
    if vehicle_type is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.vehicle_type == vehicle_type
        ]
    if asset_class is not None:
        instruments = [
            instrument
            for instrument in instruments
            if EXPOSURE_BY_ID[instrument.exposure_id].asset_class == asset_class
        ]
    if exposure is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.exposure_id == exposure
        ]
    if core is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.is_core_instrument is core
        ]
    if available_for_simulation is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.available_for_portfolio is available_for_simulation
        ]
    if benchmark_eligible is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.available_as_benchmark is benchmark_eligible
        ]
    if defensive_eligible is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.available_as_defensive_asset is defensive_eligible
        ]
    if provider is not None:
        instruments = [
            instrument
            for instrument in instruments
            if instrument.provider_name.lower() == provider.lower()
        ]
    if region is not None:
        instruments = [
            instrument
            for instrument in instruments
            if region.lower()
            in EXPOSURE_BY_ID[instrument.exposure_id].geographic_scope.lower()
        ]
    if query is not None and query.strip():
        normalized_query = query.strip().lower()
        instruments = [
            instrument
            for instrument in instruments
            if _matches_query(instrument.id, normalized_query)
            or _matches_query(instrument.legal_name, normalized_query)
            or _matches_query(instrument.short_name, normalized_query)
            or (
                instrument.isin is not None
                and _matches_query(instrument.isin, normalized_query)
            )
            or _matches_query(
                EXPOSURE_BY_ID[instrument.exposure_id].display_name,
                normalized_query,
            )
            or any(
                _matches_query(listing.ticker, normalized_query)
                or _matches_query(listing.data_provider_symbol, normalized_query)
                for listing in LISTINGS_BY_INSTRUMENT_ID[instrument.id]
            )
        ]
    return InstrumentsResponse(
        instruments=[instrument_to_response(instrument) for instrument in instruments]
    )


@router.get("/instruments/{instrument_id}", response_model=InstrumentInfoResponse)
def get_instrument_endpoint(instrument_id: str) -> InstrumentInfoResponse:
    """Return one catalog instrument by stable ID."""
    try:
        return instrument_to_response(INSTRUMENT_BY_ID[instrument_id])
    except KeyError as exc:
        raise bad_request_from_exception(
            UnknownInstrumentError(f"Unknown instrument: {instrument_id}")
        ) from exc


def _matches_query(value: str, query: str) -> bool:
    return query in value.lower()
