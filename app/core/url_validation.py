
import asyncio
import ipaddress
import socket
from urllib.parse import urlsplit

from app.core.exceptions import BadRequestException


async def validate_webhook_url(url: str) -> None:
    parsed = urlsplit(url)

    if parsed.scheme not in {"http", "https"}:
        raise BadRequestException(
            "Webhook URL must use HTTP or HTTPS"
        )

    if not parsed.hostname:
        raise BadRequestException("Invalid webhook URL")

    if parsed.username or parsed.password:
        raise BadRequestException(
            "Webhook URL must not contain credentials"
        )

    if parsed.fragment:
        raise BadRequestException(
            "Webhook URL must not contain a fragment"
        )

    hostname = parsed.hostname.rstrip(".").lower()

    if (
        hostname == "localhost"
        or hostname.endswith(".localhost")
        or hostname.endswith(".local")
        or hostname.endswith(".internal")
    ):
        raise BadRequestException(
            "Webhook URL cannot target internal hosts"
        )

    try:
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError:
        raise BadRequestException("Invalid webhook URL port")

    try:
        # Handle URLs containing an IP address directly.
        try:
            address = ipaddress.ip_address(hostname)
            addresses = [address]

        except ValueError:
            # Resolve domain names, including IPv4 and IPv6 records.
            loop = asyncio.get_running_loop()

            results = await loop.getaddrinfo(
                hostname,
                port,
                family=socket.AF_UNSPEC,
                type=socket.SOCK_STREAM,
            )

            addresses = [
                ipaddress.ip_address(result[4][0])
                for result in results
            ]

        if not addresses:
            raise BadRequestException(
                "Webhook hostname did not resolve"
            )

        # Reject the hostname if ANY resolved address is not public.
        for address in addresses:
            if not address.is_global:
                raise BadRequestException(
                    "Webhook URL cannot resolve to a non-public IP address"
                )

    except (socket.gaierror, TimeoutError):
        raise BadRequestException(
            "Could not resolve webhook hostname"
        )
