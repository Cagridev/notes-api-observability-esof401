from fastapi import FastAPI

app = FastAPI(title="Notes API")


@app.get("/health")
def health():
    return {"status": "ok"}