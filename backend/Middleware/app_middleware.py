from fastapi.middleware.cors import CORSMiddleware
import os
from API_Serve import app

FRONTEND_URL = os.getenv("FRONTEND_URL", "")

app.add_middleware(
    CORSMiddleware,
    allow_origins=(
        ["http://localhost:8501", "http://127.0.0.1:8501", FRONTEND_URL]
        if FRONTEND_URL
        else ["http://localhost:8501", "http://127.0.0.1:8501"]
    ),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
