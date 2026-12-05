import os, secrets, hashlib, uuid
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from questions import question, ISLANDS
from judge import evaluate, JudgeUnavailable

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
@asynccontextmanager
async def lifespan(app):
    app.state.pool=ConnectionPool(os.environ['DATABASE_URL'],min_size=1,max_size=8,kwargs={'row_factory':dict_row,'prepare_threshold':None},open=False)
    app.state.pool.open(wait=True)
    yield
    app.state.pool.close()
app=FastAPI(title='Kraken’s Mystic Mission',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('FRONTEND_ORIGINS','http://localhost:5173').split(','),allow_methods=['GET','POST'],allow_headers=['Authorization','Content-Type','X-Admin-Key'])
def pool(): return app.state.pool
def admin(x_admin_key:str=Header(default='')):
    key=os.getenv('ADMIN_KEY','')
    if len(key)<24 or not secrets.compare_digest(x_admin_key,key): raise HTTPException(401,'Organizer authorization required')
def bearer(authorization:str=Header(default='')):
    if not authorization.startswith('Bearer '): raise HTTPException(401,'Captain authorization required')
    return digest(authorization[7:])
def event(c): return c.execute('select *,now() as server_now from event_state where id=1').fetchone()
def sync(c):
    e=event(c)
    if e['starts_at'] and e['starts_at']<=e['server_now']:
        if e['ends_at']<=e['server_now']:
            c.execute("update captains set status='expired',reason='Event time ended' where status in ('ready','sailing')")
        else: c.execute("update captains set status='sailing' where status='ready'")
    return e
def captain(c,token,lock=False):
    p=c.execute('select * from captains where token_hash=%s'+(' for update' if lock else ''),(token,)).fetchone()
    if not p: raise HTTPException(401,'Invalid session')
    return p
def view(p,e):
    data={k:p[k] for k in ('captain','ship','vessel','language','status','progress','finished_at','reason')}
    data.update(starts_at=e['starts_at'],ends_at=e['ends_at'],server_now=e['server_now'],islands=ISLANDS)
    if p['status']=='sailing' and p['progress']<10:
        q=question(p['progress'],p['variant']);q.pop('tests');data['question']=q
    return data
class Invite(BaseModel): captain:str=Field(min_length=1,max_length=60)
class Join(BaseModel):
    invite:str=Field(min_length=12,max_length=100)
    ship:str=Field(min_length=1,max_length=60)
    vessel:Literal['Sloop','Brigantine','Galleon']
    language:Literal['python','c','java']
class Start(BaseModel): minutes:int=Field(default=180,ge=1,le=360)
class Submission(BaseModel): question:int=Field(ge=0,le=9); source:str=Field(min_length=1,max_length=20000)
class Violation(BaseModel): reason:Literal['tab_hidden','window_blur','page_exit','declared_defeat']
class Kick(BaseModel): id:uuid.UUID; reason:str=Field(min_length=1,max_length=160)
@app.get('/health')
def health():
    with pool().connection() as c: c.execute('select 1')
    return {'ok':True,'judge_configured':bool(os.getenv('JUDGE0_URL'))}
@app.post('/admin/invite',dependencies=[Depends(admin)])
def invite(body:Invite):
    name=body.captain.strip()
    if not name: raise HTTPException(400,'Captain name required')
    code=secrets.token_urlsafe(24)
    with pool().connection() as c:
        e=c.execute('select * from event_state where id=1 for update').fetchone()
        if e['starts_at']: raise HTTPException(409,'Registration closed')
        c.execute('insert into captains(captain,invite_hash,variant) values(%s,%s,%s)',(name,digest(code),secrets.randbelow(3)))
    return {'captain':name,'invite':code}
@app.post('/join')
def join(body:Join):
    if not body.ship.strip(): raise HTTPException(400,'Ship name required')
    token=secrets.token_urlsafe(32)
    with pool().connection() as c:
        e=c.execute('select *,now() as server_now from event_state where id=1 for update').fetchone()
        if e['starts_at']: raise HTTPException(409,'Registration closed')
        p=c.execute("update captains set token_hash=%s,ship=%s,vessel=%s,language=%s,status='ready' where invite_hash=%s and status='invited' returning *",(digest(token),body.ship.strip(),body.vessel,body.language,digest(body.invite.strip()))).fetchone()
        if not p: raise HTTPException(409,'Invalid or already-used invitation')
        return {'token':token,'state':view(p,e)}
@app.post('/admin/start',dependencies=[Depends(admin)])
def start(body:Start):
    if not os.getenv('JUDGE0_URL'): raise HTTPException(503,'Configure the code judge first')
    with pool().connection() as c:
        e=c.execute("update event_state set starts_at=now(),ends_at=now()+%s*interval '1 minute' where id=1 and starts_at is null returning *",(body.minutes,)).fetchone()
        if not e: raise HTTPException(409,'Event already started')
        sync(c)
    return e
@app.get('/me')
def me(token=Depends(bearer)):
    with pool().connection() as c:
        e=sync(c);return view(captain(c,token),e)
@app.get('/leaderboard')
def leaderboard():
    with pool().connection() as c:
        e=sync(c)
        rows=c.execute("select captain,ship,vessel,progress,status,finished_at from captains where status!='invited' order by case status when 'finished' then 0 when 'sailing' then 1 when 'ready' then 1 when 'expired' then 2 else 3 end,progress desc,finished_at asc nulls last,advanced_at asc nulls last,id").fetchall()
    return {'rows':rows,'starts_at':e['starts_at'],'ends_at':e['ends_at'],'server_now':e['server_now']}
@app.get('/admin/roster',dependencies=[Depends(admin)])
def roster():
    with pool().connection() as c:
        e=sync(c);rows=c.execute('select id,captain,ship,language,progress,status,reason,finished_at from captains order by captain').fetchall()
    return {'event':e,'rows':rows}
@app.post('/admin/disqualify',dependencies=[Depends(admin)])
def kick(body:Kick):
    with pool().connection() as c:
        p=c.execute("update captains set status='disqualified',reason=%s where id=%s and status in ('invited','ready','sailing','finished') returning id",(body.reason,body.id)).fetchone()
        if not p: raise HTTPException(409,'Cannot disqualify this captain')
        c.execute('insert into violations(captain_id,reason) values(%s,%s)',(p['id'],body.reason))
    return {'ok':True}
@app.post('/violation')
def violation(body:Violation,token=Depends(bearer)):
    with pool().connection() as c:
        e=sync(c);p=captain(c,token,True)
        if p['status']=='sailing' or (p['status']=='ready' and body.reason=='declared_defeat'):
            status='defeated' if body.reason=='declared_defeat' else 'disqualified'
            p=c.execute('update captains set status=%s,reason=%s where id=%s returning *',(status,body.reason,p['id'])).fetchone()
            c.execute('insert into violations(captain_id,reason) values(%s,%s)',(p['id'],body.reason))
        return view(p,e)
@app.post('/submit')
def submit(body:Submission,token=Depends(bearer)):
    sid=uuid.uuid4()
    with pool().connection() as c:
        e=sync(c);p=captain(c,token,True)
        if p['status']!='sailing' or p['progress']!=body.question: raise HTTPException(409,'Challenge is no longer active')
        if p['pending_at'] and (e['server_now']-p['pending_at']).total_seconds()<100: raise HTTPException(409,'Submission already being judged')
        c.execute('update captains set pending_id=%s,pending_at=now() where id=%s',(sid,p['id']))
        c.execute("insert into submissions(id,captain_id,question,source,verdict) values(%s,%s,%s,%s,'Judging')",(sid,p['id'],body.question,body.source))
    q=question(body.question,p['variant'])
    try: verdict,passed,total=evaluate(body.source,p['language'],q['tests'])
    except JudgeUnavailable: verdict,passed,total='Judge unavailable',0,len(q['tests'])
    with pool().connection() as c:
        e=sync(c);p=captain(c,token,True)
        c.execute('update submissions set verdict=%s where id=%s',(verdict,sid))
        if p['pending_id']==sid:
            c.execute('update captains set pending_id=null,pending_at=null where id=%s',(p['id'],))
            if verdict=='Accepted' and p['status']=='sailing' and p['progress']==body.question:
                p=c.execute("update captains set progress=progress+1,advanced_at=clock_timestamp(),status=case when progress=9 then 'finished' else status end,finished_at=case when progress=9 then clock_timestamp() else finished_at end where id=%s returning *",(p['id'],)).fetchone()
        return {'verdict':verdict,'passed':passed,'total':total,'state':view(p,e)}
