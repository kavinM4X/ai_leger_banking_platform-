import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import PORT
from routers import auth, customer, collections, analytics, dashboard, tickets, faq

app = FastAPI(
    title="Ledger Banking AI Platform API",
    description="Unified FastAPI server consolidating Node Express backend and Python Flask RAG microservice.",
    version="2.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all route modules
app.include_router(auth.router)
app.include_router(customer.router)
app.include_router(collections.router)
app.include_router(analytics.router)
app.include_router(dashboard.router)
app.include_router(tickets.router)
app.include_router(faq.router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "Unified FastAPI Backend",
        "docs": "/docs",
        "redoc": "/redoc"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
