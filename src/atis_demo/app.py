"""Minimaler Webdienst mit Health- und Metrik-Endpunkt."""

import os
import time

from bottle import Bottle, response
from waitress import serve

from atis_demo._version import __version__

app = Bottle()
STARTED = time.time()
REQUESTS = {"total": 0}


@app.hook("before_request")
def count_request():
    REQUESTS["total"] += 1


@app.get("/")
def index():
    env = os.environ.get("APP_ENVIRONMENT", "local")
    return {"app": "atis-demo", "version": __version__, "environment": env}


@app.get("/health")
def health():
    # APP_FORCE_UNHEALTHY=1 simuliert ein kaputtes Release (Rollback-Uebung).
    broken = os.environ.get("APP_FORCE_UNHEALTHY") == "1"
    if broken:
        response.status = 503
    return {
        "status": "error" if broken else "ok",
        "version": __version__,
        "environment": os.environ.get("APP_ENVIRONMENT", "local"),
    }


@app.get("/metrics")
def metrics():
    """Textformat, das Prometheus lesen kann."""
    response.content_type = "text/plain; version=0.0.4"
    return (
        "# TYPE atis_demo_requests_total counter\n"
        f"atis_demo_requests_total {REQUESTS['total']}\n"
        "# TYPE atis_demo_uptime_seconds gauge\n"
        f"atis_demo_uptime_seconds {time.time() - STARTED:.0f}\n"
        "# TYPE atis_demo_build_info gauge\n"
        f'atis_demo_build_info{{version="{__version__}"}} 1\n'
    )

@app.get("/api/ping")
def ping():
    return {"pong": True} 



def main():
    host = os.environ.get("APP_HOST", "0.0.0.0")
    port = int(os.environ.get("APP_PORT", "8000"))
    serve(app, host=host, port=port)


if __name__ == "__main__":
    main()
