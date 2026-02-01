from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.endpoints import pages

from app.db.base import Base
from app.db.session import engine

from sqladmin import Admin
from app.admin.views import ApplicantAdmin, ApplicationAdmin
from app.core.config import settings


app = FastAPI(title="Система анализа поступления")
app.mount("/static", StaticFiles(directory="app/templates/static"), name="static")
Base.metadata.create_all(bind=engine)

import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)

admin = Admin(
    app,
    engine,
    title="Админка"
)
admin.add_view(ApplicantAdmin)
admin.add_view(ApplicationAdmin)

app.include_router(pages.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=str(settings.SERVER_HOST), port=int(settings.SERVER_PORT), access_log=True)
