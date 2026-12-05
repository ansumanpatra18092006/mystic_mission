"""Deterministic, server-only puzzle variants. No participant code is executed."""
import random, hashlib
ISLANDS=['Whispering Cove','Echo Ruins','Ember Isle','Phantom Reef','Skull Crown']
VESSELS={'Sloop':{'health':85,'fuel':95,'speed':3,'attack':2},'Brigantine':{'health':95,'fuel':90,'speed':2,'attack':3},'Galleon':{'health':110,'fuel':85,'speed':1,'attack':4}}
ROUTES={'safe':{'fuel':6,'seconds':24,'gold':12},'risky':{'fuel':10,'seconds':10,'gold':20}}
UPGRADES={'repair':(25,25),'fuel':(20,25),'sails':(40,1),'cannon':(40,1)}
TOTAL=30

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
    elif i==6: title='Repair sequence';code=assign('x',a)+'\n'+loop('i',0,3,line('x *= 2'))+'\n'+out('x');ans=a*8
    elif i==7: title='Correct the lookout';kind='choice';prompt=f'A loop must visit exactly indices 0 through {n-1}. Select the correct loop header.'; options=[f'for i in range({n})',f'for i in range(1, {n})',f'for i in range({n+1})',f'for i in range(1, {n+1})'] if py else [f'for (int i=0; i<{n}; i++)',f'for (int i=1; i<{n}; i++)',f'for (int i=0; i<={n}; i++)',f'for (int i=1; i<={n}; i++)'];ans=options[0]
    elif i==8: title='Deck grid'; code=assign('x',0)+'\n'+loop('i',0,a,loop('j',0,b,line('x += 1')))+'\n'+out('x');ans=a*b
    elif i==9: title='Launch manifest';kind='order';prompt='Arrange these instructions to compute the sum of all values in an array, then display it.'; options=['Initialize sum to 0','Visit each array element, adding it to sum','Display sum after the loop'];ans=list(options)
    elif i==10: title='Storm compass';code=assign('x',0)+'\n'+loop('i',1,n+1,line('x += i'))+'\n'+out('x');ans=n*(n+1)//2
    elif i==11: title='Broken loop';kind='choice';prompt=f'A binary search over a sorted array has low=0, high={n}. Which expression computes the lower midpoint without adding low and high directly? (integer arithmetic)';options=['low + (high - low) // 2' if py else 'low + (high - low) / 2','high - low','low + high','(high - low) * 2'];ans=options[0]
    elif i==12: title='Wave checksum';code=assign('x',0)+'\n'+loop('i',0,n,line('x += i * i'))+'\n'+out('x');ans=sum(j*j for j in range(n))
    elif i==13: title='Volcano path';kind='choice';prompt='Which data structure removes the most recently inserted item first?';options=['Stack','Queue','Min-heap','FIFO buffer'];ans=options[0]
    elif i==14: title='Lava steps';code=assign('x',a)+'\n'+loop('i',0,n,line('x += i % 3'))+'\n'+out('x');ans=a+sum(j%3 for j in range(n))
    elif i==15: title='Shortest crossing';prompt=f'Undirected weighted graph: A–B={a}, B–C={b}, A–C={a+b+2}. What is the shortest distance from A to C?';ans=a+b
    elif i==16: title='Reef search';prompt=f'Binary search on a sorted array of {2**n-1} elements: maximum key comparisons, one per iteration?';ans=n
    elif i==17: title='Phantom stack';prompt=f'An empty stack receives PUSH({a}), PUSH({b}), POP, PUSH({n}), POP. What value remains on top?';ans=a
    elif i==18: title='Navigation procedure';kind='order';prompt='Order the steps of breadth-first search from a start vertex.';options=['Mark the start visited and enqueue it','Dequeue the next vertex','Enqueue each unvisited neighbor and mark it visited; repeat dequeue while queue is nonempty'];ans=list(options)
    elif i==19: title='Tidal complexity';kind='choice';prompt='An outer loop runs n times. Its inner loop doubles j starting at 1 until j >= n. Tight asymptotic running time?';options=['Θ(n log n)','Θ(n)','Θ(log n)','Θ(n²)'];ans=options[0]
    elif i==20: title='Kraken tentacle I';code=assign('x',1)+'\n'+loop('i',1,n+1,line('x *= i'))+'\n'+out('x');import math;ans=math.factorial(n)
    elif i==21: title='Kraken tentacle II';prompt=f'How many unordered pairs of distinct items can be chosen from {n+3} items?';ans=(n+3)*(n+2)//2
    elif i==22: title='Kraken tentacle III';prompt=f'Maximum sum of a nonempty contiguous subarray of [{-a}, {b}, {-1}, {n}, {-b}]?';ans=b-1+n
    elif i==23: title='Kraken tentacle IV';prompt=f'Compute gcd({a*b}, {b*n}).';import math;ans=math.gcd(a*b,b*n)
    elif i==24: title='Kraken tentacle V';kind='choice';prompt='Which algorithm finds shortest paths from one source in a graph with nonnegative edge weights?';options=['Dijkstra','Depth-first search alone','Selection sort','Binary search'];ans=options[0]
    elif i==25: title='Kraken tentacle VI';prompt=f'How many edges are in a tree with {n+5} vertices?';ans=n+4
    elif i==26: title='Kraken tentacle VII';prompt=f'Array [{a}, {b}, {n}, {a}, {b}]. How many distinct values occur?';ans=len({a,b,n})
    elif i==27: title='Kraken tentacle VIII';kind='order';prompt='Arrange the steps of insertion sort for one new element.';options=['Save the new element as key','Shift larger elements of the sorted prefix one position right','Insert the key into the resulting gap'];ans=list(options)
    elif i==28: title='Kraken tentacle IX';prompt=f'How many subsets (including empty) does a set of {n} distinct elements have?';ans=2**n
    else: title='Skull Crown';prompt=f'Fibonacci starts F(0)=0, F(1)=1. Compute F({n+2}).';x,y=0,1
    if i==29:
        for _ in range(n+2):x,y=y,x+y
        ans=x
    if options:rng.shuffle(options)
    return {'id':i,'title':title,'prompt':prompt,'code':code,'kind':kind,'options':options,'answer':ans,'island':ISLANDS[island(i)]}

def correct(q,answer):
    if q['kind']=='number': return isinstance(answer,str) and answer.strip()==str(q['answer'])
    return answer==q['answer']
