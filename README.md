[![size_badge](https://img.shields.io/github/repo-size/andrey-git/pysensibo?style=for-the-badge&cacheSeconds=3600)](https://github.com/andrey-git/pysensibo)
[![version_badge](https://img.shields.io/github/v/release/andrey-git/pysensibo?label=Latest%20release&style=for-the-badge&cacheSeconds=3600)](https://github.com/andrey-git/pysensibo/releases/latest)
[![download_badge](https://img.shields.io/pypi/dm/pysensibo?style=for-the-badge&cacheSeconds=3600)](https://github.com/andrey-git/pysensibo/releases/latest)
![GitHub Repo stars](https://img.shields.io/github/stars/andrey-git/pysensibo?style=for-the-badge&cacheSeconds=3600)
![GitHub Issues or Pull Requests](https://img.shields.io/github/issues/andrey-git/pysensibo?style=for-the-badge&cacheSeconds=3600)
![GitHub License](https://img.shields.io/github/license/andrey-git/pysensibo?style=for-the-badge&cacheSeconds=3600)

[![Made for Home Assistant](https://img.shields.io/badge/Made_for-Home%20Assistant-blue?style=for-the-badge&logo=homeassistant)](https://github.com/home-assistant)

[![Sponsor me](https://img.shields.io/badge/Sponsor-Me-blue?style=for-the-badge&logo=github)](https://github.com/sponsors/gjohansson-ST)
[![Discord](https://img.shields.io/discord/872446427664625664?style=for-the-badge&label=Discord&cacheSeconds=3600)](https://discord.gg/EG7cWFQMGW)

# pysensibo
asyncio-friendly python API for Sensibo (https://sensibo.com). Supported on Python 3.11+

Package has been made specifically for [Home Assistant](https://www.home-assistant.io/)

For example usage see test-files

## Event stream

The Sensibo API has an event stream (Server-Sent Events) that tells when a device
changes. With an open stream there is no need to poll the devices frequently:

```python
from contextlib import aclosing

from pysensibo import (
    EVENT_CHANGED,
    EVENT_HELLO,
    EVENT_MEASUREMENTS,
    SensiboClient,
    update_measurements,
)

data = await client.async_get_devices_data()
async with aclosing(client.async_stream_events()) as events:
    async for event in events:
        if event.name == EVENT_MEASUREMENTS and update_measurements(data, event):
            continue  # data has the new measurements
        if event.name in (EVENT_HELLO, EVENT_CHANGED, EVENT_MEASUREMENTS):
            data = await client.async_get_devices_data()
```

`aclosing` closes the connection at once when the loop stops before the stream ends.

Each event is a `SensiboEvent`: `name` is one of the names below and `data` is the
JSON object of the event. `id` is the device or the motion sensor of the event, and
`device_id` is the device, also for an event of its motion sensor.

- `hello`: the stream is open, get the devices now.
- `measurements`: new measurements of a device or a motion sensor. The event has the
  same measurements object as the result of `async_get_devices_data`.
  `update_measurements` puts it into `data.raw` and `data.parsed` in place. It
  returns `False` when the device or the motion sensor is not in the data: get the
  devices again in that case.
- `changed`: something else changed on the device (the AC state, a timer, the
  connection, the room occupancy...), get the devices again. The room occupancy
  (`room_occupied`) is not in the measurements of an event: when it changes, the API
  sends a `changed` event.
- `resync`: the API closes the stream, open it again.

The iteration stops when the API closes the stream (at least one time in some
hours). Open it again after a delay with a random part, and make the delay longer
after each failure. While the stream is not open, poll as before. While it is open,
a slow poll (15 minutes or more) is still necessary, because not every field has an
event.

Errors of `async_stream_events`:

- `StreamUnavailableError`: the API does not accept the stream now. Wait at least
  its `retry_after` seconds. `retry_after` is an attribute of each `SensiboError`
  and is `None` when the API gave no value.
- `AuthenticationError`: the API key is not valid.
- `aiohttp.ClientError` or `TimeoutError`: the connection broke. The API sends a
  heartbeat every 120 seconds, and the read timeout is 5 minutes.
