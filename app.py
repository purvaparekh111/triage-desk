from pathlib import Path
from typing import Literal
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from local_app import Issue, analyze

app = FastAPI(title="TriageDesk demo", version="0.2.0")

def now(): return datetime.now(timezone.utc).isoformat()

class Review(BaseModel):
    status: Literal['proposed','approved','rejected','resolved']
    action: Literal['approve','reject','resolve']
    note: str = Field(min_length=5,max_length=500)

@app.get('/')
def home():
    return FileResponse(Path(__file__).parent/'index.html')

@app.get('/api/health')
def health():
    return {'status':'ok','mode':'browser-local','analysis':'rules'}

@app.post('/api/analyze',status_code=201)
def create(issue: Issue):
    if len(issue.title.strip())<3 or len(issue.description.strip())<10:
        raise HTTPException(422,'Provide a meaningful title and description')
    result,mode=analyze(issue)
    created=now()
    return {'id':str(uuid4()),'title':issue.title,'description':issue.description,'analysis':{**result.model_dump(),'mode':mode},'created':created,'status':'proposed','resolution':'','events':[{'action':'proposed','created':created,'note':'Rule-based proposal generated'}]}

@app.post('/api/review')
def review(body: Review):
    if len(body.note.strip())<5: raise HTTPException(422,'Provide a substantive review note')
    before,after={'approve':('proposed','approved'),'reject':('proposed','rejected'),'resolve':('approved','resolved')}[body.action]
    if body.status!=before: raise HTTPException(409,'Invalid state transition')
    return {'status':after,'event':{'action':body.action,'created':now(),'note':body.note.strip()}}

@app.get('/assets/hosted.css', include_in_schema=False)
def stylesheet(): return FileResponse(Path(__file__).parent/'frontend'/'hosted.css', media_type='text/css')

@app.get('/assets/hosted.js', include_in_schema=False)
def javascript(): return FileResponse(Path(__file__).parent/'frontend'/'hosted.js', media_type='application/javascript')
