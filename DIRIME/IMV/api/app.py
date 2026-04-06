from fastapi import FastAPI
from IMV.api.notaria_router import router as notaria_router

app = FastAPI(
    title="DIRIME API",
    description="Sistema notarial soberano KALIL",
    version="0.5.0"
)

app.include_router(notaria_router)

@app.get("/health")
async def health():
    from IMV.core.scalar_s import ScalarS
    s = ScalarS().calculate()
    return {"status": "ok", "sistema": "DIRIME", "version": "0.5.0", "scalar_s": s["s"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
