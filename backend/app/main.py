from fastapi import FastAPI

app = FastAPI(title="Garment Inventory API", version="1.0.0")

@app.get('/health')
async def health():
    return {"ok": True}
