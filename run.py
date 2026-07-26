import uvicorn
from app.config import settings

if __name__ == "__main__":
    print(f"[*] Starting ResumeForge AI Server on http://localhost:{settings.PORT}")
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.PORT, reload=False)
