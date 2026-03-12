import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import BusinessException
from app.core.logger import setup_logging
from app.core.response import error_response
from app.tasks.scheduler import start_scheduler, stop_scheduler


setup_logging()
settings = get_settings()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info('Application startup')
    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()
        logger.info('Application shutdown')


app = FastAPI(title='Smart Ticket System', version='1.0.0', lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
app.mount(settings.static_url_prefix, StaticFiles(directory=settings.upload_dir), name='uploads')
app.include_router(api_router, prefix=settings.api_prefix)


@app.exception_handler(BusinessException)
async def business_exception_handler(_: Request, exc: BusinessException):
    return error_response(exc.code, exc.message, 400)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    return error_response(4220, str(exc), 422)


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception):
    logger.exception('Unhandled exception: %s', exc)
    return error_response(5000, 'Internal server error', 500)


@app.get('/health')
def health_check():
    return {'status': 'ok'}
