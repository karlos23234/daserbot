import time
import aiohttp


class DashRateService:
    def __init__(self, ttl: int = 120) -> None:
        self.ttl = ttl
        self._cached_rate: float | None = None
        self._cached_at: float = 0.0

    async def get_dash_usd(self) -> float:
        now = time.monotonic()
        if self._cached_rate is not None and (now - self._cached_at) < self.ttl:
            return self._cached_rate

        sources = [
            self._from_coingecko,
            self._from_coinbase,
        ]
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
            for fetcher in sources:
                try:
                    rate = await fetcher(session)
                    if rate and rate > 0:
                        self._cached_rate = rate
                        self._cached_at = now
                        return rate
                except Exception:
                    continue

        if self._cached_rate is not None:
            return self._cached_rate
        raise RuntimeError("Չհաջողվեց ստանալ DASH/USD փոխարժեքը")

    async def _from_coingecko(self, session: aiohttp.ClientSession) -> float:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=dash&vs_currencies=usd"
        async with session.get(url) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return float(data["dash"]["usd"])

    async def _from_coinbase(self, session: aiohttp.ClientSession) -> float:
        url = "https://api.coinbase.com/v2/prices/DASH-USD/spot"
        async with session.get(url) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return float(data["data"]["amount"])
