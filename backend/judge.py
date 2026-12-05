import os,base64,time,httpx
class JudgeUnavailable(Exception): pass
def evaluate(source,language,tests):
 url=os.getenv('JUDGE0_URL','').rstrip('/')
 if not url: raise JudgeUnavailable('Code judge not configured')
 ids={'python':71,'c':50,'java':62}; lid=int(os.getenv('JUDGE0_'+language.upper()+'_ID',ids[language]))
 headers={os.getenv('JUDGE0_TOKEN_HEADER','X-Auth-Token'):os.environ['JUDGE0_TOKEN']} if os.getenv('JUDGE0_TOKEN') else {}
 def enc(s): return base64.b64encode(s.encode()).decode()
 try:
  with httpx.Client(base_url=url,headers=headers,timeout=12) as c:
   r=c.post('/submissions/batch',params={'base64_encoded':'true'},json={'submissions':[dict(source_code=enc(source),language_id=lid,stdin=enc(inp),cpu_time_limit=2,wall_time_limit=5,memory_limit=262144,enable_network=False) for inp,_ in tests]});r.raise_for_status();tokens=[x['token'] for x in r.json()]
   if len(tokens)!=len(tests): raise JudgeUnavailable('Incomplete judge response')
   deadline=time.monotonic()+55
   while time.monotonic()<deadline:
    r=c.get('/submissions/batch',params=dict(tokens=','.join(tokens),base64_encoded='true',fields='token,status,stdout'));r.raise_for_status();rows={x['token']:x for x in r.json()['submissions']}
    if all(t in rows and rows[t]['status']['id']>2 for t in tokens):
     if any(rows[t]['status']['id'] in (13,14) for t in tokens): raise JudgeUnavailable('Judge infrastructure error')
     passed=sum(rows[t]['status']['id']==3 and base64.b64decode(rows[t].get('stdout') or '').decode(errors='replace').strip()==tests[i][1].strip() for i,t in enumerate(tokens))
     return 'Accepted' if passed==len(tests) else 'Compilation error' if any(rows[t]['status']['id']==6 for t in tokens) else 'Wrong answer / runtime or time limit',passed,len(tests)
    time.sleep(1)
 except (httpx.HTTPError,KeyError,ValueError,TypeError) as e: raise JudgeUnavailable('Judge temporarily unavailable') from e
 raise JudgeUnavailable('Judge timed out')
