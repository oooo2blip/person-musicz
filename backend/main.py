from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routers import music, auth

app = FastAPI(title="Music Collection API", description="Personal Music Collection Web API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(music.router, prefix="/api/music", tags=["music"])

@app.get("/")
def root():
    return {"message": "Music Collection API is running"}
