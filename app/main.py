from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routers import image_processing


def create_app() -> FastAPI:
    app = FastAPI(
        title="PNRPU Image Recognition Service",
        description="Сервис распознавания объектов и дефектов на изображениях",
        version="0.1.0",
    )

    app.include_router(
        image_processing.router,
        prefix="/api/images",
        tags=["image-processing"],
    )

    # статика
    app.mount("/static", StaticFiles(directory="static"), name="static")

    # шаблоны
    templates = Jinja2Templates(directory="templates")

    @app.get("/", include_in_schema=False)
    async def index(request: Request):
        return templates.TemplateResponse("index.html", {"request": request})

    return app


app = create_app()
