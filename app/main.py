from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from app.graph import GraphStore
from app.agent import build_agent
import logging

@asynccontextmanager
async def lifespan(app):
    store=GraphStore()
    try:
        store.initialize(); app.state.store=store; app.state.agent=build_agent(store); yield
    finally: store.close()
app=FastAPI(title='Entertainment Discovery Agent',lifespan=lifespan)
class Ask(BaseModel): question:str=Field(min_length=2,max_length=1000)
@app.get('/')
def home(): return FileResponse(Path(__file__).resolve().parents[1]/'static'/'index.html')
@app.get('/health')
def health(request:Request):
    try: request.app.state.store.query('RETURN 1 AS ok'); return {'status':'ok'}
    except Exception: raise HTTPException(503,'Graph unavailable')
@app.post('/api/discover')
def discover(body:Ask,request:Request):
    try:
        result=request.app.state.agent.invoke({'question':body.question})
        return {k:result[k] for k in ('answer','results','mode','anchors')}
    except Exception:
        logging.exception('Discovery failed'); raise HTTPException(503,'Discovery temporarily unavailable')
