from fastapi import FastAPI
from app.api.routes import auth,tasks,teams

app = FastAPI()
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(teams.router)



@app.get("/health")
def health_check():
    return {"status": "ok"}


