"""The web application.

    pip install -e ".[web]"
    teif-web                      # http://127.0.0.1:8000

Set ANTHROPIC_API_KEY to let the agent answer free questions; without it the
agent replies from the explanation catalogue. Imported invoices are kept in
TEIF_DATA_DIR (default ~/.teif-checker).
"""

from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI

from .. import __version__
from . import agent
from .routes import ask
from .routes import audit
from .routes import check
from .routes import clients
from .routes import invoice_delete
from .routes import invoice_detail
from .routes import invoice_import
from .routes import invoice_list
from .routes import invoice_sample
from .routes import invoice_zip
from .routes import pages
from .routes import sample

app = FastAPI(title="teif-checker", version=__version__, docs_url="/api/docs", redoc_url=None)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "version": __version__, "agent": "ai" if agent.configured() else "offline"}


app.include_router(check.router)
app.include_router(sample.router)
app.include_router(ask.router)
app.include_router(invoice_import.router)
app.include_router(invoice_list.router)
app.include_router(invoice_detail.router)
app.include_router(invoice_delete.router)
app.include_router(invoice_zip.router)
app.include_router(audit.router)
app.include_router(clients.router)
app.include_router(invoice_sample.router)
pages.mount(app)


def main() -> None:
    import uvicorn

    # Local by default: the page receives invoices, so it is not exposed
    # unless the operator asks for it.
    uvicorn.run(app, host=os.environ.get("TEIF_WEB_HOST", "127.0.0.1"),
                port=int(os.environ.get("TEIF_WEB_PORT", "8000")))


if __name__ == "__main__":
    main()
