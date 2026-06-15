import logging.config
from contextlib import asynccontextmanager  # <-- ADD THIS IMPORT
from typing import Annotated

import structlog
import uvicorn
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

# ✅ Import the database setup
from app.database import Base, engine

# ✅ Import models BEFORE create_all (so SQLAlchemy knows what to create)
from app.models import audit_model, consent_model, policy_model

# ✅ Import your routes
from app.routes import audit_routes, consent_routes, policy_routes

# Import all the new security functions and models
from security import (
    Token,
    TokenData,
    authenticate_user,
    create_access_token,
    get_current_admin_user,
    get_current_compliance_user,
    get_current_user,
)

# ------------------- Logging Configuration -------------------
# (Logging config code remains the same)
logging.config.dictConfig(
    {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "structlog.stdlib.ProcessorFormatter",
                "processor": structlog.processors.JSONRenderer(),
                "foreign_pre_chain": [
                    structlog.stdlib.add_log_level,
                    structlog.stdlib.add_logger_name,
                ],
            },
        },
        "handlers": {
            "default": {
                "level": "INFO",
                "class": "logging.StreamHandler",
                "formatter": "json",
            },
        },
        "loggers": {
            "": {"handlers": ["default"], "level": "INFO", "propagate": True},
        },
    }
)

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
)
log = structlog.get_logger("main")


# ------------------- Lifespan Event (NEW) -------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # This code runs *before* the application starts
    try:
        log.info("Starting application... creating/checking database tables")
        # This will now ALSO create the 'audit_logs' table
        Base.metadata.create_all(bind=engine)
        log.info("✅ Database tables ready")
    except Exception as e:
        log.error("❌ Error creating database tables", error=str(e))

    yield  # This is where the application runs

    # This code runs *after* the application shuts down
    log.info("Application shutting down.")


# ------------------- Application Setup -------------------

app = FastAPI(title="GDPR Consent Manager", lifespan=lifespan)  # <-- ADD LIFESPAN HERE

# Include your routers
app.include_router(consent_routes.router)
app.include_router(policy_routes.router)
app.include_router(audit_routes.router)

# ------------------- Startup Event (OLD) -------------------
# --- THIS BLOCK IS NOW REMOVED ---


# ------------------- Health Check -------------------
@app.get("/health")
def health_check():
    """Basic health check endpoint."""
    log.info("Health check performed")
    return {"status": "ok", "database_connection": "connected"}


# ------------------- Authentication Endpoints -------------------
@app.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> dict[str, str]:
    log.info("Token requested", username=form_data.username)
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = {"sub": user["username"], "role": user["role"]}
    access_token = create_access_token(data=token_data)
    log.info("Token issued", username=user["username"], role=user["role"])
    return {"access_token": access_token, "token_type": "bearer"}


# ------------------- Role-based Access Tests -------------------
@app.get("/users/me")
async def read_users_me(
    current_user: Annotated[TokenData, Depends(get_current_user)],
) -> TokenData:
    log.info("User accessed self-info", username=current_user.username)
    return current_user


@app.get("/admin/test")
async def read_admin_test(
    current_user: Annotated[TokenData, Depends(get_current_admin_user)],
) -> dict[str, str]:
    log.info("Admin endpoint accessed", username=current_user.username)
    return {"message": f"Welcome, Admin {current_user.username}!"}


@app.get("/compliance/test")
async def read_compliance_test(
    current_user: Annotated[TokenData, Depends(get_current_compliance_user)],
) -> dict[str, str]:
    log.info("Compliance endpoint accessed", username=current_user.username)
    return {"message": f"Welcome, Compliance Officer {current_user.username}!"}


# ------------------- Local Run -------------------
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
