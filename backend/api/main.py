from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import auth, users, keywords, papers, admin

app = FastAPI(
    title="PaperMonitorSite API",
    description="API for paper monitoring and recommendation system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "PaperMonitorSite API is running"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(keywords.router, prefix="/api/keywords", tags=["keywords"])
app.include_router(papers.router, prefix="/api/papers", tags=["papers"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
