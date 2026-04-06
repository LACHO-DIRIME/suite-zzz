from fastapi import FastAPI
from api.notaria_router import router as notaria_router

app = FastAPI(
    title="10197210DRM API",
    description="Sistema notarial soberano 10197216KLL",
    version="0.5.0"
)

app.include_router(notaria_router)

@app.get("/health")
async def health():
    from IMV.core.scalar_s import ScalarS
    s = ScalarS().calculate()
    return {"status": "ok", "sistema": "10197210DRM", "version": "0.5.0", "scalar_s": s["s"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
