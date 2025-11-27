from fastapi import FastAPI

app = FastAPI(title="Problem Detection system")


@app.get("/")
async def read_root():
    return {"message": "System start"}
