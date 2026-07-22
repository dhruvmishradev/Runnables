from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.news_summarizer import router as news_router
from backend.city_assistant import router as city_router

app = FastAPI(title="AI Agent UIs API Backend")

# Setup CORS to allow Next.js dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(news_router, prefix="/api")
app.include_router(city_router, prefix="/api/city-assistant")

@app.get("/")
def read_root():
    return {"status": "running", "message": "FastAPI Backend for AI Agents is up and running!"}

@app.get("/api/config/status")
def get_config_status():
    import os
    return {
        "MISTRAL_API_KEY": bool(os.getenv("MISTRAL_API_KEY")),
        "TAVILY_API_KEY": bool(os.getenv("TAVILY_API_KEY")),
        "OPENWEATHER_API_KEY": bool(os.getenv("OPENWEATHER_API_KEY")),
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
