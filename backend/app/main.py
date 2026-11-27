from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.routers import auth, device, loan
from app.core.rate_limiter import limiter


app = FastAPI(
    title="LeihBox API",
    description="Backend für die Geräteausleihe",
    version="1.0.0",
    docs_url=None
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS"
    ],
    allow_headers=[
        "Authorization",
        "Content-Type"
    ]
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    return response

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentifizierung"]
)

app.include_router(
    device.router,
    prefix="/devices",
    tags=["Geräteverwaltung"]
)

app.include_router(
    loan.router,
    prefix="/loans",
    tags=["Ausleihverwaltung"]
)

@app.get("/", tags=["Allgemein"])
def root():
    return {"message": "Willkommen bei LeihBox"}

@app.get("/health", tags=["Allgemein"])
def health():
    return {"status": "ok"}

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Swagger UI"
    )

    html = response.body.decode("utf-8")

    dark_css = """
    <style>
        body {
            background-color: #171717 !important;
            color: #eeeeee !important;
        }

        .swagger-ui {
            filter: invert(88%) hue-rotate(180deg);
        }

        .swagger-ui img,
        .swagger-ui svg {
            filter: invert(100%) hue-rotate(180deg);
        }
    </style>
    """

    html = html.replace("</head>", dark_css + "</head>")

    return HTMLResponse(content=html)
