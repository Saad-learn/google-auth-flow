from fastapi import FastAPI
from .routes import auth_routes
from .database import engine, Base
from .models import auth_models  


app = FastAPI(title = "Auth API")

Base.metadata.create_all(bind=engine)
@app.get("/")
def home():
    return {"message" : "Wellcome to FastAPI Application"}

app.include_router(auth_routes.router)