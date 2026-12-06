"""Tests for the requests to the API."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from aiohttp import ClientSession
from aresponses import ResponsesMockServer

from pysensibo import SensiboClient
from pysensibo.exceptions import AuthenticationError, SensiboError

HOST = "home.sensibo.com"
PATH = "/api/v2/users/me/pods"


async def test_get_devices(aresponses: ResponsesMockServer) -> None:
    """The client returns the JSON of the API."""
    aresponses.add(
        HOST,
        PATH,
        "GET",
        aresponses.Response(
            text='{"status": "success"}', content_type="application/json"
        ),
    )
    async with ClientSession() as session:
        client = SensiboClient("test-key", session)
        assert await client.async_get_devices() == {"status": "success"}


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (401, AuthenticationError),
        (500, SensiboError),
    ],
)
async def test_get_devices_error(
    aresponses: ResponsesMockServer, status: int, error: type[Exception]
) -> None:
    """An error status raises after the retries."""
    for _ in range(4):
        aresponses.add(HOST, PATH, "GET", aresponses.Response(status=status))
    async with ClientSession() as session:
        client = SensiboClient("test-key", session)
        with patch("pysensibo.asyncio.sleep"), pytest.raises(error):
            await client.async_get_devices()
    aresponses.assert_plan_strictly_followed()
