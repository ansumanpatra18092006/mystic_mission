import os, secrets, hashlib, uuid
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from fastapi.encoders import jsonable_encoder
from questions import question, ISLANDS, VESSELS, ROUTES, UPGRADES, TOTAL, correct, island
from datetime import timedelta
from ranking import rank_rows
from discipline import BROWSER_REASONS, consequence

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
def event(c): return c.execute('select *,clock_timestamp() as server_now from event_state where id=1 for share').fetchone()
def sync(c):
    e=event(c)
    if e['starts_at'] and e['starts_at']<=e['server_now']:
        if e['ends_at']<=e['server_now']:
            c.execute("update captains set status='expired',reason='Event time ended' where status in ('ready','sailing')")
        else: c.execute("update captains set status='sailing' where status='ready'")
    return e
def violation_count(c, captain_id):
    return c.execute('select count(*) as n from violations where captain_id=%s and reason=any(%s) and incident_id is not null',(captain_id,list(BROWSER_REASONS))).fetchone()['n']
def captain(c,token,lock=False):
    p=c.execute('select * from captains where token_hash=%s'+(' for update' if lock else ''),(token,)).fetchone()
    if not p: raise HTTPException(401,'Invalid session')
    return p
def view(p,e,c):
    data={k:p[k] for k in ('captain','ship','vessel','language','status','progress','finished_at','reason')}
    data.update({k:p[k] for k in ('health','fuel','gold','speed','attack','boss_hp','route','available_at')})
    data.update(violation_count=violation_count(c,p['id']),penalty_until=p['penalty_until'])
    data.update(starts_at=e['starts_at'],ends_at=e['ends_at'],server_now=e['server_now'],islands=ISLANDS)
    if p['status']=='sailing' and p['progress']<TOTAL and not (p['penalty_until'] and p['penalty_until']>e['server_now']):
        if not p['route'] and 10<=p['progress']<20: data['choose_route']=True
        else:
            q=question(p['progress'],p['variant'],p['language'],p['route'] or 'safe');q.pop('answer');data['question']=q
    return data
class Invite(BaseModel): captain:str=Field(min_length=1,max_length=60)
class Join(BaseModel):
    invite:str=Field(min_length=12,max_length=100)
    ship:str=Field(min_length=1,max_length=60)
    vessel:Literal['Sloop','Brigantine','Galleon']
    language:Literal['python','c','java']
class Start(BaseModel): minutes:Literal[90]=90
class End(BaseModel): confirmation:Literal['END EVENT']; starts_at:datetime
class Reset(BaseModel): confirmation:Literal['RESET EVENT']; starts_at:datetime
class Submission(BaseModel): question:int=Field(ge=0,le=29); answer:str|list[str]
class Violation(BaseModel):
    reason:Literal['tab_hidden','window_blur','page_exit','declared_defeat']
    incident_id:uuid.UUID|None=None
class Kick(BaseModel): id:uuid.UUID; reason:str=Field(min_length=1,max_length=160)
@app.get('/health')
def health():
    with pool().connection() as c: c.execute('select 1')
    return {'ok':True,'mode':'strategy'}
@app.post('/admin/invite',dependencies=[Depends(admin)])
def invite(body:Invite):
    name=body.captain.strip()
    if not name: raise HTTPException(400,'Captain name required')
    code=secrets.token_urlsafe(24)
    with pool().connection() as c:
        e=c.execute('select * from event_state where id=1 for update').fetchone()
        if e['starts_at']: raise HTTPException(409,'Registration closed')
        c.execute('insert into captains(captain,invite_hash,variant) values(%s,%s,%s)',(name,digest(code),secrets.randbelow(2147483647)))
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
        v=VESSELS[body.vessel]
        p=c.execute('update captains set health=%s,fuel=%s,speed=%s,attack=%s where id=%s returning *',(v['health'],v['fuel'],v['speed'],v['attack'],p['id'])).fetchone()
        return {'token':token,'state':view(p,e,c)}
@app.post('/admin/start',dependencies=[Depends(admin)])
def start(body:Start):
    with pool().connection() as c:
        e=c.execute("update event_state set starts_at=now(),ends_at=now()+interval '90 minutes' where id=1 and starts_at is null returning *").fetchone()
        if not e: raise HTTPException(409,'Event already started')
        sync(c)
    return e
@app.post('/admin/end',dependencies=[Depends(admin)])
def end(body:End):
    with pool().connection() as c:
        e=c.execute('select * from event_state where id=1 for update').fetchone()
        if not e['starts_at']: raise HTTPException(409,'Event has not started')
        if e['starts_at']!=body.starts_at: raise HTTPException(409,'Event changed; refresh dashboard')
        now=c.execute('select clock_timestamp() as t').fetchone()['t']
        if e['ends_at']<=now: raise HTTPException(409,'Event already ended')
        c.execute('update event_state set ends_at=%s where id=1',(now,))
        return sync(c)
@app.get('/me')
def me(token=Depends(bearer)):
    with pool().connection() as c:
        e=sync(c);return view(captain(c,token),e,c)
def ranked_captains(c,e):
    rows=c.execute("""
        select p.id,p.captain,p.ship,p.vessel,p.language,p.progress,p.status,
               p.reason,p.finished_at,p.advanced_at,p.health,p.fuel,p.gold,p.boss_hp,
               coalesce(s.incorrect_attempts,0) as incorrect_attempts,
               (select count(*) from violations v where v.captain_id=p.id and v.incident_id is not null) as violation_count
        from captains p
        left join (select captain_id,count(*) as incorrect_attempts from submissions
                   where verdict='Incorrect' group by captain_id) s on s.captain_id=p.id
    """).fetchall()
    return rank_rows(rows, started=bool(e['starts_at']))
def results_final(e):
    return bool(e['ends_at'] and e['server_now']>=e['ends_at'])
@app.get('/leaderboard')
def leaderboard():
    with pool().connection() as c:
        e=sync(c)
        public_fields=('captain','ship','vessel','progress','status','finished_at','advanced_at','health','fuel','gold','boss_hp','incorrect_attempts','violation_count','rank')
        rows=[{k:r[k] for k in public_fields} for r in ranked_captains(c,e) if r['status']!='invited']
        return {'rows':rows,'starts_at':e['starts_at'],'ends_at':e['ends_at'],'server_now':e['server_now'],'final':results_final(e)}
@app.get('/admin/roster',dependencies=[Depends(admin)])
def roster():
    with pool().connection() as c:
        e=sync(c);rows=ranked_captains(c,e)
        return {'event':e,'rows':rows,'final':results_final(e)}
@app.get('/admin/history',dependencies=[Depends(admin)])
def history():
    with pool().connection() as c:
        return {'events':c.execute('select id,starts_at,ends_at,archived_at,jsonb_array_length(results) as teams from event_history order by starts_at desc').fetchall()}
@app.get('/admin/history/{archive_id}',dependencies=[Depends(admin)])
def archived_results(archive_id:uuid.UUID):
    with pool().connection() as c:
        row=c.execute('select * from event_history where id=%s',(archive_id,)).fetchone()
        if not row: raise HTTPException(404,'Archive not found')
        return row
@app.post('/admin/reset',dependencies=[Depends(admin)])
def reset(body:Reset):
    with pool().connection() as c:
        # Exclusive event lock serializes reset against gameplay, registration and launch.
        e=c.execute('select *,clock_timestamp() as server_now from event_state where id=1 for update').fetchone()
        if not results_final(e): raise HTTPException(409,'Only an ended event can be reset')
        if e['starts_at']!=body.starts_at: raise HTTPException(409,'Event changed; refresh dashboard')
        e=sync(c)
        rows=ranked_captains(c,e)
        archive=c.execute('insert into event_history(starts_at,ends_at,results) values(%s,%s,%s) returning id',(e['starts_at'],e['ends_at'],Jsonb(jsonable_encoder(rows)))).fetchone()
        # Archive and reset are one transaction. Delete dependents first.
        c.execute('delete from submissions')
        c.execute('delete from violations')
        c.execute('delete from captains')
        c.execute('update event_state set starts_at=null,ends_at=null where id=1')
        return {'ok':True,'archive_id':archive['id']}
@app.post('/admin/disqualify',dependencies=[Depends(admin)])
def kick(body:Kick):
    with pool().connection() as c:
        event(c)
        p=c.execute("update captains set status='disqualified',reason=%s where id=%s and status in ('invited','ready','sailing','finished','expired') returning id",(body.reason,body.id)).fetchone()
        if not p: raise HTTPException(409,'Cannot disqualify this captain')
        c.execute('insert into violations(captain_id,reason) values(%s,%s)',(p['id'],body.reason))
    return {'ok':True}
@app.post('/violation')
def violation(body:Violation,token=Depends(bearer)):
    with pool().connection() as c:
        e=sync(c);p=captain(c,token,True)
        e['server_now']=c.execute('select clock_timestamp() as t').fetchone()['t']
        if body.reason=='declared_defeat' and p['status'] in ('ready','sailing'):
            p=c.execute("update captains set status='defeated',reason=%s where id=%s returning *",(body.reason,p['id'])).fetchone()
            c.execute('insert into violations(captain_id,reason) values(%s,%s)',(p['id'],body.reason))
        elif body.reason in BROWSER_REASONS and p['status']=='sailing' and e['server_now']<e['ends_at']:
            if body.incident_id is None: raise HTTPException(400,'Incident ID required; refresh before event')
            inserted=c.execute('insert into violations(captain_id,reason,incident_id) values(%s,%s,%s) on conflict(captain_id,incident_id) do nothing returning id',(p['id'],body.reason,body.incident_id)).fetchone()
            if inserted:
                status,until=consequence(violation_count(c,p['id']),e['server_now'],p['available_at'])
                p=c.execute('update captains set status=%s,reason=%s,penalty_until=%s where id=%s returning *',(status,body.reason if status=='disqualified' else 'First violation: 60-second penalty',until,p['id'])).fetchone()
        return view(p,e,c)
class Route(BaseModel): route:Literal['safe','risky']
class Upgrade(BaseModel): item:Literal['repair','fuel','sails','cannon']
def active(c,token):
    e=sync(c);p=captain(c,token,True)
    if p['status']!='sailing': raise HTTPException(409,'Voyage not active')
    e['server_now']=c.execute('select clock_timestamp() as t').fetchone()['t']
    if e['server_now']>=e['ends_at']: raise HTTPException(409,'Event time ended')
    if p['penalty_until'] and p['penalty_until']>e['server_now']: raise HTTPException(409,'Violation penalty active')
    return p,e
@app.post('/route')
def route(body:Route,token=Depends(bearer)):
    with pool().connection() as c:
        p,e=active(c,token)
        if not 10<=p['progress']<20 or p['route']: raise HTTPException(409,'Route already chosen or unavailable')
        r=ROUTES[body.route]
        if p['fuel']<r['fuel']: raise HTTPException(409,'Refuel first')
        p=c.execute("update captains set route=%s,fuel=fuel-%s,available_at=greatest(now(),coalesce(available_at,now()))+%s*interval '1 second' where id=%s returning *",(body.route,r['fuel'],max(2,r['seconds']-p['speed']*2),p['id'])).fetchone()
        return view(p,e,c)
@app.post('/upgrade')
def upgrade(body:Upgrade,token=Depends(bearer)):
    with pool().connection() as c:
        p,e=active(c,token);cost,amount=UPGRADES[body.item]
        field={'repair':'health','fuel':'fuel','sails':'speed','cannon':'attack'}[body.item]
        cap={'health':120,'fuel':120,'speed':6,'attack':6}[field]
        if p['gold']<cost or p[field]>=cap: raise HTTPException(409,'Insufficient gold or upgrade already at maximum')
        p=c.execute(f'update captains set gold=gold-%s,{field}=least(%s,{field}+%s) where id=%s returning *',(cost,cap,amount,p['id'])).fetchone()
        return view(p,e,c)
@app.post('/submit')
def submit(body:Submission,token=Depends(bearer)):
    import json
    with pool().connection() as c:
        p,e=active(c,token)
        if p['progress']!=body.question: raise HTTPException(409,'Challenge is no longer active')
        if p['available_at'] and p['available_at']>e['server_now']: raise HTTPException(409,'Ship is still sailing or recovering')
        if 10<=p['progress']<20 and not p['route']: raise HTTPException(409,'Select your route first')
        if len(json.dumps(body.answer))>2000: raise HTTPException(400,'Answer too long')
        q=question(p['progress'],p['variant'],p['language'],p['route'] or 'safe')
        ok=correct(q,body.answer); verdict='Accepted' if ok else 'Incorrect'
        judged_at=c.execute('select clock_timestamp() as t').fetchone()['t']
        if judged_at>=e['ends_at']: raise HTTPException(409,'Event time ended')
        c.execute('insert into submissions(id,captain_id,question,source,verdict,created_at) values(%s,%s,%s,%s,%s,%s)',(uuid.uuid4(),p['id'],body.question,json.dumps(body.answer),verdict,judged_at))
        if not ok:
            damage=12 if p['route']=='risky' else 6
            p=c.execute("update captains set health=greatest(1,health-%s),available_at=now()+%s*interval '1 second' where id=%s returning *",(damage,30 if p['health']<=damage else 15,p['id'])).fetchone()
        else:
            reward=ROUTES[p['route']]['gold'] if p['route'] else 12
            # Damage distribution guarantees the boss is defeated on gate 30, never earlier.
            boss= max(0,100-(p['progress']-19)*10) if p['progress']>=20 else 100
            delay=0 if p['progress']==29 else max(1,8-p['attack']) if p['progress']>=20 else max(1,8-p['speed'])
            if p['health']<=20: delay+=8
            p=c.execute("update captains set progress=progress+1,gold=gold+%s,boss_hp=%s,route=null,available_at=now()+%s*interval '1 second',advanced_at=%s,status=case when progress=29 then 'finished' else status end,finished_at=case when progress=29 then %s else finished_at end where id=%s returning *",(reward,boss,delay,judged_at,judged_at,p['id'])).fetchone()
        return {'verdict':verdict,'state':view(p,e,c)}
