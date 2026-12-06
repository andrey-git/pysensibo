"""Tests for the devices data."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from aiohttp import ClientSession
from syrupy.assertion import SnapshotAssertion

from pysensibo import SensiboClient

RESPONSE = Path(__file__).parent.parent / "examples" / "response.json"


async def test_get_devices_data(snapshot: SnapshotAssertion) -> None:
    """The devices of the example response are parsed."""
    async with ClientSession() as session:
        client = SensiboClient("test-key", session)
        with patch.object(
            client, "async_get_devices", return_value=json.loads(RESPONSE.read_text())
        ):
            data = await client.async_get_devices_data()

    # asdict lets syrupy sort the sets of the devices.
    assert {uid: asdict(device) for uid, device in data.parsed.items()} == snapshot
