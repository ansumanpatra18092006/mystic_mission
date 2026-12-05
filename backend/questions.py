"""Deterministic, server-only puzzle variants. No participant code is executed."""
import random, hashlib
ISLANDS=['Whispering Cove','Echo Ruins','Ember Isle','Phantom Reef','Skull Crown']
VESSELS={'Sloop':{'health':85,'fuel':95,'speed':3,'attack':2},'Brigantine':{'health':95,'fuel':90,'speed':2,'attack':3},'Galleon':{'health':110,'fuel':85,'speed':1,'attack':4}}
ROUTES={'safe':{'fuel':6,'seconds':24,'gold':12},'risky':{'fuel':10,'seconds':10,'gold':20}}
UPGRADES={'repair':(25,25),'fuel':(20,25),'sails':(40,1),'cannon':(40,1)}
TOTAL=30
# Six introductory, fifteen intermediate, nine advanced gates.
def difficulty(i): return "easy" if i<6 else "medium" if i<21 else "hard"

def island(i): return 0 if i<10 else 1 if i<13 else 2 if i<16 else 3 if i<20 else 4

def question(i,seed,lang,route='safe'):
    rng=random.Random(f'{seed}:{i}:{lang}:{route}')
    a,b,n=rng.randint(2,9),rng.randint(2,8),rng.randint(3,8)
    if route=='risky': n+=3
    # Every gate has its own algorithm pattern and deterministic numeric variant.
    py=lang=='python'; java=lang=='java'
    def loop(var,start,stop,body):
        if py:return f'for {var} in range({start}, {stop}):\n'+ '\n'.join('    '+s for s in body.splitlines())
        return f'for (int {var} = {start}; {var} < {stop}; {var}++) {{\n'+ '\n'.join('    '+s for s in body.splitlines())+'\n}'
    def assign(v,x):return f'{v} = {x}' if py else f'int {v} = {x};'
    def line(s):return s if py else s+';'
    def out(v):return f'print({v})' if py else f'System.out.println({v});' if java else f'printf("%d", {v});'
    title=''; code=''; prompt='Enter the exact integer output.'; kind='number'; options=None
    if i==0: title='Supply ledger'; code=assign('x',a)+'\n'+line(f'x += {b}')+'\n'+out('x'); ans=a+b
    elif i==1: title='Rope bundles'; code=out(f'{a} * {b} + {n}');ans=a*b+n
    elif i==2: title='Cargo remainder'; code=out(f'{a*b+n} % {b}');ans=(a*b+n)%b
    elif i==3: title='Sail counter';code=assign('x',a)+'\n'+loop('i',0,n,line('x += 2'))+'\n'+out('x');ans=a+2*n
    elif i==4: title='Signal parity';code=assign('x',a)+'\n'+loop('i',0,n,line('x += i % 2'))+'\n'+out('x');ans=a+n//2
    elif i==5: title='Anchor division'; code=out(f'{a*b+n} // {b}' if py else f'{a*b+n} / {b}');ans=(a*b+n)//b
    elif i==6: title='Repair sequence'; code=assign('x',a)+'\n'+loop('i',1,n,line('x = x * 2 - i'))+'\n'+out('x'); ans=a
    elif i==7: title='Correct the lookout';kind='choice';prompt=f'An array has {n} elements. A loop must visit every adjacent pair (i, i+1) exactly once. Select the correct loop header.'; options=[f'for i in range({n-1})',f'for i in range(1, {n})',f'for i in range({n})',f'for i in range(1, {n+1})'] if py else [f'for (int i=0; i<{n-1}; i++)',f'for (int i=1; i<{n}; i++)',f'for (int i=0; i<{n}; i++)',f'for (int i=1; i<={n}; i++)'];ans=options[0]
    elif i==8: title='Deck grid'; code=assign('x',0)+'\n'+loop('i',0,n,loop('j',0,'i',line('x += j + 1')))+'\n'+out('x');ans=sum(j+1 for i in range(n) for j in range(i))
    elif i==9: title='Launch manifest';kind='order';prompt='Arrange the phases of a prefix-sum algorithm that preprocesses the zero-indexed array before receiving inclusive range sum queries [L,R].'; options=['Initialize P[0] = 0','Build P[i+1] = P[i] + A[i] for each i in ascending order','Read the query bounds L and R','Return P[R+1] - P[L]'];ans=list(options)
    elif i==10: title='Storm compass';code=assign('x',0)+'\n'+loop('i',1,n+1,line('x += i * (i % 3)'))+'\n'+out('x');ans=sum(i*(i%3) for i in range(1,n+1))
    elif i==11: title='Broken loop';kind='choice';prompt='Binary search for the first index with A[i] >= target uses a half-open interval [low, high). After computing mid, A[mid] >= target. Which update preserves the answer and guarantees progress?';options=['high = mid','high = mid - 1','low = mid + 1','low = mid'];ans=options[0]
    elif i==12: title='Wave checksum';code=assign('x',0)+'\n'+loop('i',0,n,loop('j',0,b,line('x += (i + j) % 3')))+'\n'+out('x');ans=sum((i+j)%3 for i in range(n) for j in range(b))
    elif i==13: title='Volcano path';prompt=f'A queue starts with [{a}, {b}, {n}] (front first). Repeat {n} times: dequeue x; enqueue x+1; enqueue 2*x. What is the front value afterward?';from collections import deque; d=deque([a,b,n]);
    elif i==14: title='Lava steps';code=assign('x',a)+'\n'+loop('i',0,n,line('x = (x * 3 + i) % 17'))+'\n'+out('x');ans=a
    elif i==15: title='Shortest crossing';prompt=f'Undirected weighted graph: A–B={a}, A–C={a+b}, B–C=1, B–D={n+2}, C–D={n}, A–D={a+n+5}. What is the shortest distance from A to D?';ans=a+1+n
    elif i==16: title='Reef search';prompt=f'Binary search for a missing key larger than every element in a sorted array of {2**n-2} elements. Use inclusive low/high and floor midpoint. How many comparisons, one per iteration?';ans=n
    elif i==17: title='Phantom stack';prompt=f'Evaluate the postfix expression: {a} {b} + {n} * {a} - {b} +';ans=(a+b)*n-a+b
    elif i==18: title='Navigation procedure';kind='order';prompt='Order the phases of breadth-first search to find a shortest path in an unweighted graph.';options=['Set start distance to 0 and enqueue start','Dequeue vertices and assign distance+1 to unvisited neighbors, recording parents and enqueuing them','Stop when the target is dequeued (or the queue is exhausted)','If reached, reconstruct the path by following parents from target to start'];ans=list(options)
    elif i==19: title='Tidal complexity';kind='choice';prompt='For i = 1,2,4,8,... up to n, an inner loop runs exactly i times. What is the tight total running time?';options=['Θ(n)','Θ(n log n)','Θ(log n)','Θ(n²)'];ans=options[0]
    elif i==20: title='Kraken tentacle I';prompt=f'Compute the number of ways to climb {n+3} stairs using steps of size 1 or 2, where order matters.';x,y=1,1
    elif i==21: title='Kraken tentacle II';prompt=f'0/1 knapsack: capacity {n+5}. Items (weight,value): (2,{a+3}), (3,{b+4}), (4,{n+5}), (5,{a+b+2}), (6,{a+n+1}). Each item can be used once. Find the maximum total value.';items=[(2,a+3),(3,b+4),(4,n+5),(5,a+b+2),(6,a+n+1)];ans=max(sum(v for j,(w,v) in enumerate(items) if mask>>j&1) for mask in range(32) if sum(w for j,(w,v) in enumerate(items) if mask>>j&1)<=n+5)
    elif i==22: title='Kraken tentacle III';arr=[-a,b,-1,n,-b,a+2,-n,b+3,-2];prompt=f'Maximum sum of a nonempty contiguous subarray of {arr}?';ans=max(sum(arr[l:r]) for l in range(len(arr)) for r in range(l+1,len(arr)+1))
    elif i==23: title='Kraken tentacle IV';prompt=f'How many integers k with 1 <= k <= {a*b+n*3} are divisible by exactly one of {a} and {b} (not both)?';import math;limit=a*b+n*3;ans=limit//a+limit//b-2*(limit//math.lcm(a,b))
    elif i==24: title='Kraken tentacle V';prompt=f'An undirected graph has edges A-B:{a}, A-C:{b}, B-C:2, B-D:{n}, C-D:3, C-E:{a+2}, D-E:1, A-E:{a+b+n}. What is the total weight of a minimum spanning tree?';edges=[(a,0,1),(b,0,2),(2,1,2),(n,1,3),(3,2,3),(a+2,2,4),(1,3,4),(a+b+n,0,4)];groups=list(range(5));ans=0
    elif i==25: title='Kraken tentacle VI';prompt=f'A recursive function has f(0)=1, f(1)=2, and f(k)=2*f(k-1)+f(k-2) for k>=2. Compute f({n+3}) modulo 97.';x,y=1,2
    elif i==26: title='Kraken tentacle VII';arr=[a,b,n,a+1,b-1,n+2,a,b+2];prompt=f'Find the length of the longest strictly increasing subsequence of {arr}. Elements need not be contiguous.';dp=[1]*len(arr);ans=1
    elif i==27: title='Kraken tentacle VIII';arr=[a,b,n,a-1,b+2,n-2,a+3];prompt=f'Count inversions in {arr}. An inversion is a pair i<j with A[i]>A[j].';ans=sum(arr[j]<arr[k] for k in range(len(arr)) for j in range(k+1,len(arr)))
    elif i==28: title='Kraken tentacle IX';prompt=f'Grid paths from (0,0) to ({n},{a}) using only right and up moves. The cell (1,1) is forbidden. How many paths avoid it?';import math;ans=math.comb(n+a,n)-2*math.comb(n+a-2,n-1)
    else: title='Skull Crown';prompt=f'Using unlimited coins of denominations 1, {a}, and {a+b}, what is the minimum number of coins required to make {a*b+n+10}?';target=a*b+n+10;dp=[0]+[target+1]*target;ans=0
    if i==6:
        for j in range(1,n):ans=ans*2-j
    if i==13:
        for _ in range(n):
            x=d.popleft();d.extend([x+1,2*x])
        ans=d[0]
    if i==14:
        for j in range(n):ans=(ans*3+j)%17
    if i==20:
        for _ in range(n+3):x,y=y,x+y
        ans=x
    if i==24:
        for w,u,v in sorted(edges):
            if groups[u]!=groups[v]:
                old,new=groups[v],groups[u];groups=[new if g==old else g for g in groups];ans+=w
    if i==25:
        for _ in range(n+3):x,y=y,(2*y+x)%97
        ans=x
    if i==26:
        for j in range(len(arr)):
            dp[j]=1+max((dp[k] for k in range(j) if arr[k]<arr[j]),default=0)
        ans=max(dp)
    if i==29:
        for j in range(1,target+1):dp[j]=1+min(dp[j-c] for c in (1,a,a+b) if c<=j)
        ans=dp[target]
    if options:rng.shuffle(options)
    return {'id':i,'difficulty':difficulty(i),'title':title,'prompt':prompt,'code':code,'kind':kind,'options':options,'answer':ans,'island':ISLANDS[island(i)]}

def correct(q,answer):
    if q['kind']=='number': return isinstance(answer,str) and answer.strip()==str(q['answer'])
    return answer==q['answer']
