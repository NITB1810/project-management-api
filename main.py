from fastapi import FastAPI
from fastapi.responses import RedirectResponse

import models
from db import create_db_and_tables
from routers.auth import router as auth_router
from routers.projects import router as project_router
from routers.tasks import router as task_router
from routers.users import router as user_router
from routers.analytics import router as analytics_router
from routers.comments import router as comments_router

app = FastAPI()

@app.get("/")
def redirect_to_docs():
    return RedirectResponse(url="docs")


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(project_router)
app.include_router(task_router)
app.include_router(comments_router)
app.include_router(analytics_router)

