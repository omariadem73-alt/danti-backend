from fastapi import FastAPI

app = FastAPI(title="DANTI Voice Agent")

@app.get("/")
def health_check():
    return {"status": "ok", "service": "DANTI"}
