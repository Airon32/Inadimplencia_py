from ipaddress import ip_address, ip_network
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.config import get_settings

class NetworkRestrictionMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, allowed_networks: list[str] = None):
        super().__init__(app)
        settings = get_settings()
        networks = allowed_networks or settings.allowed_networks
        self.networks = []
        for n in networks:
            try:
                self.networks.append(ip_network(n, strict=False))
            except ValueError:
                pass

    async def dispatch(self, request: Request, call_next):
        # Always allow static files and health checks
        if request.url.path.startswith("/static") or request.url.path == "/health":
            return await call_next(request)

        client_host = request.client.host if (request.client and request.client.host) else "127.0.0.1"
        if client_host in ["localhost", "testclient"]:
            client_host = "127.0.0.1"

        try:
            client_ip = ip_address(client_host)
            if not any(client_ip in net for net in self.networks):
                return JSONResponse(
                    status_code=403,
                    content={"detail": f"Acesso negado: IP {client_host} fora da rede corporativa autorizada."}
                )
        except ValueError:
            return JSONResponse(status_code=403, content={"detail": "Origem de rede inválida."})

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        )
        response.headers["Cache-Control"] = "no-store"
        return response
