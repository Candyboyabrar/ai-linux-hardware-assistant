from fastapi import FastAPI
from backend.hardware import get_full_hardware_info

app = FastAPI(
    title="AI Linux Hardware Assistant",
    description="AI-powered Linux hardware monitoring API",
    version="1.0.0"
)


@app.get("/")
def home():

    return {
        "message": "Welcome to AI Linux Hardware Assistant",
        "status": "Running"
    }


@app.get("/hardware")
def hardware_info():

    return get_full_hardware_info()


@app.get("/health")
def health_check():

    return {
        "status": "Healthy"
    }
