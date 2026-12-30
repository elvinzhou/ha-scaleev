from homeassistant.config_entries import ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.scaleev.api import parse_qr, qr_serial_from_link
from custom_components.scaleev.const import DOMAIN

from .common import API, make_entry, mock_api, set_world

QR_LINK = "https://demo.scaleev.scaletech.xyz/stations/qr/QR123"
SETTINGS = {"target_kwh": 60, "cable_sensor": "binary_sensor.car_cable", "vehicle_tracker": "device_tracker.car",
            "radius": 150, "notify_service": "notify.mobile_app_pat", "pay_timeout": 10}


def test_parse_links_and_serials():
    assert qr_serial_from_link("https://collectron.scaleev.scaletech.xyz/stations/qr/AL9012A2GS9V00309P") == "AL9012A2GS9V00309P"
    assert qr_serial_from_link("collectron.scaleev.scaletech.xyz/stations/qr/AB%2012?x=1") == "AB 12"
    assert qr_serial_from_link("https://collectron.scaleev.scaletech.xyz/map") is None
    assert parse_qr("  AL9012A2GS9V00309P ") == "AL9012A2GS9V00309P"
    assert parse_qr("https://x.scaleev.scaletech.xyz/stations/qr/QR123") == "QR123"
    assert parse_qr("not a serial!") is None
    assert parse_qr("https://x.scaleev.scaletech.xyz/map") is None


async def _start(hass):
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})


async def test_qr_link_in_first_step(hass, aioclient_mock):
    mock_api(aioclient_mock, locations=[])  # a private property lists nothing
    async_mock_service(hass, "notify", "mobile_app_pat")
    r = await _start(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"link": QR_LINK, "api_base": API})
    assert r["step_id"] == "login"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"email": "a@b.c", "password": "pw"})
    assert r["step_id"] == "settings"  # station and connector came from the QR code
    r = await hass.config_entries.flow.async_configure(r["flow_id"], SETTINGS)
    assert r["type"] is FlowResultType.CREATE_ENTRY
    assert r["title"] == "CDN31 (Cadence)"
    assert r["data"]["station_id"] == "station-1" and r["data"]["station_serial"] == "QR123"
    assert r["data"]["connector_id"] == 1
    assert r["data"]["location_latitude"] == 37.634166


async def test_no_locations_asks_for_qr_link(hass, aioclient_mock):
    mock_api(aioclient_mock, locations=[])
    aioclient_mock.get(f"{API}/drivers/stations/scan/NOPE1234", status=404, json={"success": False, "message": "nope"})
    r = await _start(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"link": "https://demo.scaleev.scaletech.xyz", "api_base": API})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"email": "a@b.c", "password": "pw"})
    assert r["step_id"] == "qr"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"qr": "!!"})
    assert r["errors"] == {"qr": "invalid_qr"}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"qr": "NOPE1234"})
    assert r["errors"] == {"qr": "qr_not_found"}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"qr": "QR123"})  # bare serial works too
    assert r["step_id"] == "settings"


async def test_locations_error_also_asks_for_qr_link(hass, aioclient_mock):
    mock_api(aioclient_mock, locations_error=403)
    r = await _start(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"link": "https://demo.scaleev.scaletech.xyz", "api_base": API})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"email": "a@b.c", "password": "pw"})
    assert r["step_id"] == "qr"


async def test_qr_link_not_found_falls_back_to_qr_step(hass, aioclient_mock):
    mock_api(aioclient_mock, scan=False)
    aioclient_mock.get(f"{API}/drivers/stations/scan/QR123", status=404, json={"success": False, "message": "nope"})
    r = await _start(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"link": QR_LINK, "api_base": API})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"email": "a@b.c", "password": "pw"})
    assert r["step_id"] == "qr" and r["errors"] == {"base": "qr_not_found"}


async def test_qr_without_coordinates_needs_a_zone(hass, aioclient_mock):
    mock_api(aioclient_mock, scan=False, locations=[])
    aioclient_mock.get(f"{API}/drivers/stations/scan/QR123", json={"success": True, "data": {
        "id": "station-1", "name": "CDN31", "serialNumber": "QR123", "connectors": [{"connectorId": 2}]}})
    r = await _start(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"link": QR_LINK, "api_base": API})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"email": "a@b.c", "password": "pw"})
    assert r["step_id"] == "settings"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], SETTINGS)
    assert r["errors"] == {"charge_zone": "zone_required"}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {**SETTINGS, "charge_zone": "zone.home"})
    assert r["type"] is FlowResultType.CREATE_ENTRY
    assert r["data"]["connector_id"] == 2 and r["data"]["location_name"] == "QR access"


async def test_scan_without_connectors_defaults_to_connector_1(hass, aioclient_mock):
    mock_api(aioclient_mock, scan=False, locations=[])
    aioclient_mock.get(f"{API}/drivers/stations/scan/QR123", json={"success": True, "data": {"station": {
        "id": "station-1", "serialNumber": "QR123", "location": {"name": "Cadence", "latitude": 1.0, "longitude": 2.0}}}})
    r = await _start(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"link": QR_LINK, "api_base": API})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"email": "a@b.c", "password": "pw"})
    assert r["step_id"] == "settings"
    async_mock_service(hass, "notify", "mobile_app_pat")
    r = await hass.config_entries.flow.async_configure(r["flow_id"], SETTINGS)
    assert r["data"]["connector_id"] == 1 and r["data"]["station_name"] == "QR123"


async def test_connector_status_falls_back_to_qr_lookup(hass, aioclient_mock):
    """A private property answers 404 on /stations/{id}; the QR serial still gives the status."""
    mock_api(aioclient_mock, station_error=404)
    set_world(hass)
    entry = make_entry(hass)
    hass.config_entries.async_update_entry(entry, data={**entry.data, "station_serial": "QR123"})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.cdn31_connector_status").state == "Preparing"


async def test_setup_survives_when_station_cannot_be_read(hass, aioclient_mock):
    mock_api(aioclient_mock, station_error=404, scan=False)
    set_world(hass)
    entry = make_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.cdn31_connector_status").state in ("unknown", "unavailable")
