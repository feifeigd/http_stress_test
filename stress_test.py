

from aiohttp import ClientSession
from asyncio import AbstractEventLoop
import asyncio
from concurrent.futures import Future
from typing import Callable, Optional



class StressTest:
    def __init__(self, loop: AbstractEventLoop, url: str, total_requests: int, callback: Callable[[int, int], None]):
        self._loop = loop
        self._url = url
        self._total_requests = total_requests
        self._callback = callback

        self._completed_requests = 0
        self._load_test_future: Optional[Future] = None
        self._refresh_rate = total_requests // 100 if total_requests >= 100 else 1

    def start(self):
        if self._load_test_future is not None:
            raise RuntimeError("Load test already running")

        self._load_test_future = asyncio.run_coroutine_threadsafe(self._make_requests(), self._loop)

    def cancel(self):
        if self._load_test_future:
            self._loop.call_soon_threadsafe(self._load_test_future.cancel)
            self._load_test_future = None

    async def _get_url(self, session: ClientSession, url: str):
        try:
            async with session.get(url) as response:
                await response.text()
        except Exception as e:
            print(f"Request to {url} failed: {e}")

        self._completed_requests += 1
        if self._completed_requests % self._refresh_rate == 0 or self._completed_requests == self._total_requests:
            self._callback(self._completed_requests, self._total_requests)
        
    async def _make_requests(self):
        async with ClientSession() as session:
            tasks = [self._get_url(session, self._url) for _ in range(self._total_requests)]
            
            await asyncio.gather(*tasks, return_exceptions=True)
