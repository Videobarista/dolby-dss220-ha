"""Tests for the repair issues: a different server at the address, a wrong clock."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from unittest.mock import MagicMock

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.dolby_dss220.const import DOMAIN
from custom_components.dolby_dss220.soap import DSSFaultError, SystemTime
from homeassistant.const import STATE_OFF, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_platform, issue_registry as ir
from homeassistant.util import dt as dt_util

from .conftest import ENTRY_DATA
from .const import MEDIA_BLOCK, OTHER_SERVER_ID, SERVER
from .test_init import entity_id, poll, setup_entry, state

OTHER_SERVER = replace(SERVER, component_id=OTHER_SERVER_ID)


def _issue(
    issue_registry: ir.IssueRegistry, kind: str, entry: MockConfigEntry
) -> ir.IssueEntry | None:
    return issue_registry.async_get_issue(DOMAIN, f"{kind}_{entry.entry_id}")


def _clock(offset: timedelta) -> SystemTime:
    return SystemTime(time=dt_util.utcnow() + offset, time_zone="Europe/Amsterdam")


async def test_wrong_device_blocks_and_recovers(
    hass: HomeAssistant,
    mock_client: MagicMock,
    mock_config_entry: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
) -> None:
    """A different server at the address is neither read nor controlled."""
    mock_client.get_device_components.return_value = [OTHER_SERVER, MEDIA_BLOCK]
    await setup_entry(hass, mock_config_entry)

    issue = _issue(issue_registry, "wrong_device", mock_config_entry)
    assert issue is not None
    assert issue.severity is ir.IssueSeverity.ERROR
    assert issue.translation_key == "wrong_device"
    assert issue.translation_placeholders == {"name": "Dolby DSS220", "host": "192.0.2.10"}
    assert state(hass, "media_player", "media_player") == STATE_OFF
    assert state(hass, "select", "input") == STATE_UNAVAILABLE
    assert mock_config_entry.runtime_data.wrong_device is True

    # While blocked only the identity is asked for.
    mock_client.get_playback_state.reset_mock()
    mock_client.get_show_infos.reset_mock()
    await poll(hass)
    await poll(hass)
    mock_client.get_playback_state.assert_not_called()
    mock_client.get_show_infos.assert_not_called()
    assert state(hass, "media_player", "media_player") == STATE_OFF

    # The expected server answers again.
    mock_client.get_device_components.return_value = [SERVER, MEDIA_BLOCK]
    await poll(hass)
    assert _issue(issue_registry, "wrong_device", mock_config_entry) is None
    assert state(hass, "media_player", "media_player") == "playing"
    assert mock_config_entry.runtime_data.wrong_device is False


async def test_wrong_device_stays_blocked_without_identity(
    hass: HomeAssistant, mock_client: MagicMock, mock_config_entry: MockConfigEntry
) -> None:
    """When the identity cannot be read any more, the block stays."""
    mock_client.get_device_components.return_value = [OTHER_SERVER]
    await setup_entry(hass, mock_config_entry)
    mock_client.get_device_components.side_effect = DSSFaultError("NotReady", None)
    await poll(hass)
    assert state(hass, "media_player", "media_player") == STATE_OFF
    assert mock_config_entry.runtime_data.wrong_device is True


async def test_wrong_device_refuses_commands(
    hass: HomeAssistant, mock_client: MagicMock, mock_config_entry: MockConfigEntry
) -> None:
    """A command is refused even when called on the entity directly."""
    mock_client.get_device_components.return_value = [OTHER_SERVER]
    await setup_entry(hass, mock_config_entry)
    player_id = entity_id(hass, "media_player", "media_player")
    platform = next(
        platform
        for platform in entity_platform.async_get_platforms(hass, DOMAIN)
        if player_id in platform.entities
    )
    with pytest.raises(HomeAssistantError) as err:
        await platform.entities[player_id].async_media_play()
    assert err.value.translation_key == "wrong_device"
    mock_client.play.assert_not_called()


async def test_entry_without_unique_id_is_not_checked(
    hass: HomeAssistant, mock_client: MagicMock, issue_registry: ir.IssueRegistry
) -> None:
    """A server added without an identity is not compared with anything."""
    entry = MockConfigEntry(domain=DOMAIN, title="Dolby DSS220", data=dict(ENTRY_DATA))
    mock_client.get_device_components.return_value = [OTHER_SERVER]
    await setup_entry(hass, entry)
    assert _issue(issue_registry, "wrong_device", entry) is None
    assert entry.runtime_data.wrong_device is False


@pytest.mark.parametrize(
    ("offset", "translation_key", "minutes"),
    [
        (timedelta(hours=4), "clock_ahead", "240"),
        (timedelta(minutes=-10, seconds=-20), "clock_behind", "10"),
    ],
)
async def test_clock_issue(
    hass: HomeAssistant,
    mock_client: MagicMock,
    mock_config_entry: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
    offset: timedelta,
    translation_key: str,
    minutes: str,
) -> None:
    """A server clock more than 5 minutes off raises an issue; a fixed clock removes it."""
    mock_client.get_system_time.side_effect = lambda: _clock(offset)
    await setup_entry(hass, mock_config_entry)

    issue = _issue(issue_registry, "clock_offset", mock_config_entry)
    assert issue is not None
    assert issue.severity is ir.IssueSeverity.WARNING
    assert issue.translation_key == translation_key
    assert issue.translation_placeholders == {
        "name": "Dolby DSS220",
        "minutes": minutes,
        "time_zone": "Europe/Amsterdam",
    }

    mock_client.get_system_time.side_effect = lambda: _clock(timedelta(seconds=30))
    await mock_config_entry.runtime_data.async_request_full_refresh()
    await hass.async_block_till_done()
    assert _issue(issue_registry, "clock_offset", mock_config_entry) is None


async def test_clock_unknown_raises_no_issue(
    hass: HomeAssistant,
    mock_client: MagicMock,
    mock_config_entry: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Without a server time there is nothing to report."""
    mock_client.get_system_time.side_effect = DSSFaultError("NotReady", None)
    await setup_entry(hass, mock_config_entry)
    assert _issue(issue_registry, "clock_offset", mock_config_entry) is None


async def test_unload_removes_issues(
    hass: HomeAssistant,
    mock_client: MagicMock,
    mock_config_entry: MockConfigEntry,
    issue_registry: ir.IssueRegistry,
) -> None:
    """Unloading (or deleting) the entry takes its issues away."""
    mock_client.get_device_components.return_value = [OTHER_SERVER]
    await setup_entry(hass, mock_config_entry)
    assert _issue(issue_registry, "wrong_device", mock_config_entry) is not None

    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    assert _issue(issue_registry, "wrong_device", mock_config_entry) is None
