import httpx


class DeliveryHTTPClient:
    def __init__(self) -> None:
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(
                connect=5.0,
                read=15.0,
                write=10.0,
                pool=5.0,
            ),
            limits=httpx.Limits(
                max_connections=20,
                max_keepalive_connections=10,
            ),
            follow_redirects=False,
        )

    async def send(
        self,
        url: str,
        payload: bytes,
        headers: dict[str, str],
    ) -> httpx.Response:
        return await self.client.post(
            url,
            content=payload,
            headers=headers,
        )

    async def close(self) -> None:
        await self.client.aclose()