"""Repeat only the affected capacity diagnostic after changing the historical plan."""

import asyncio
import tempfile
from pathlib import Path

from .load import metadata, save
from .probes import capacity


async def main():
    data = dict(environment=metadata(), history={})
    for n in (10, 100, 1000):
        with tempfile.TemporaryDirectory() as tmp:
            result = await capacity(Path(tmp), n)
            data["history"][n] = result["historical"]
    save("history", data)


if __name__ == "__main__":
    asyncio.run(main())
