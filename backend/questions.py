"""Deterministic, server-only puzzle variants. No participant code is executed."""
import random
ISLANDS=['Whispering Cove','Echo Ruins','Ember Isle','Phantom Reef','Skull Crown']
VESSELS={'Sloop':{'health':85,'fuel':95,'speed':3,'attack':2},'Brigantine':{'health':95,'fuel':90,'speed':2,'attack':3},'Galleon':{'health':110,'fuel':85,'speed':1,'attack':4}}
ROUTES={'safe':{'fuel':6,'seconds':24,'gold':12},'risky':{'fuel':10,'seconds':10,'gold':20}}
UPGRADES={'repair':(25,25),'fuel':(20,25),'sails':(40,1),'cannon':(40,1)}
TOTAL=30
# 8 easy, 14 medium, 8 hard; difficulty is a design target.
def difficulty(i):
    return 'easy' if i<6 or 10<=i<12 else 'hard' if 18<=i<20 or i>=24 else 'medium'

def island(i): return 0 if i<10 else 1 if i<13 else 2 if i<16 else 3 if i<20 else 4

def question(i,seed,lang,route='safe'):
    if not 0 <= i < TOTAL: raise ValueError('Invalid gate')
    rng=random.Random(f'{seed}:{i}:{route}')
    a,b,n=rng.randint(2,9),rng.randint(2,8),rng.randint(4,6)
    if route=='risky': n+=1
    py=lang=='python'; java=lang=='java'
    def indent(s): return '\n'.join('    '+x for x in s.splitlines())
    def block(kind,cond,body):
        return f'{kind} {cond}:\n{indent(body)}' if py else f'{kind} ({cond}) {{\n{indent(body)}\n}}'
    def loop(v,start,stop,body):
        return f'for {v} in range({start}, {stop}):\n{indent(body)}' if py else f'for (int {v} = {start}; {v} < {stop}; {v}++) {{\n{indent(body)}\n}}'
    def assign(v,x): return f'{v} = {x}' if py else f'int {v} = {x};'
    def line(s): return s if py else s+';'
    def out(v): return f'print({v})' if py else f'System.out.println({v});' if java else f'printf("%d", {v});'
    def arr(v,x): return f'{v} = {x}' if py else ('int[] ' if java else 'int ')+v+('' if java else '[]')+' = {'+', '.join(map(str,x))+'};'
    def seq(*x): return '\n'.join(x)
    div='//' if py else '/'; AND='and' if py else '&&'; OR='or' if py else '||'
    code=''; prompt='Enter the exact integer output.'; kind='number'; options=None
    def choices(answer,*wrong): return [str(x) for x in (answer,*wrong)],str(answer)
    def order(*steps): return list(steps),list(steps)
    if i==0:
        title='Supply ledger'; code=out(f'({a} + {b}) * 2 - {n}'); v=(a+b)*2-n; kind='choice'; prompt='Select the exact integer output.'; options,ans=choices(v,v+1,v-1,v+2)
    elif i==1:
        title='Rope bundles'; kind='choice'; prompt='Fill the blank so the bonus is added only when x is even.'; code=seq(assign('x',a),block('if','x % 2 ___ 0',line(f'x += {b}')),out('x')); options,ans=choices('==','!=','>','<')
    elif i==2:
        title='Cargo remainder'; v=a*10+b; code=out(f'({v} {div} 10) + ({v} % 10)'); ans=a+b
    elif i==3:
        title='Sail counter'; code=seq(assign('x',a),loop('i',1,n+1,line('x += i')),out('x')); ans=a+n*(n+1)//2
    elif i==4:
        title='Signal parity'; kind='choice'; prompt='Which condition accepts exactly the positive even integers?'; options,ans=choices(f'x > 0 {AND} x % 2 == 0',f'x > 0 {OR} x % 2 == 0',f'x >= 0 {AND} x % 2 == 0',f'x > 0 {AND} x % 2 != 0')
    elif i==5:
        title='Broken compass'; kind='choice'; prompt=f'The loop must print integers 1 through {n}, inclusive. Which loop header fixes it?'; code=loop('i',1,n,out('i')); options,ans=choices(f'for i in range(1, {n+1}):',f'for i in range(0, {n}):',f'for i in range(2, {n+1}):',f'for i in range(1, {n}):') if py else choices(f'for (int i=1; i<={n}; i++)',f'for (int i=0; i<{n}; i++)',f'for (int i=2; i<={n}; i++)',f'for (int i=1; i<{n}; i++)')
    elif i==6:
        title='Anchor division'; code=seq(assign('x',a),loop('i',1,n+1,seq(block('if','i % 2 == 0',line('x += i')),block('if','i % 2 != 0',line('x -= i')))),out('x')); ans=a+sum(j if j%2==0 else -j for j in range(1,n+1))
    elif i==7:
        title='Lookout signal'; kind='choice'; prompt='The loop should sum the decimal digits of a positive integer. Replace the faulty update to n.'; code=seq(assign('n',100*a+10*b+n),assign('s',0),block('while','n > 0',seq(line('s += n % 10'),line('n = n % 10'))),out('s')); options,ans=choices(f'n = n {div} 10','n = n % 10','n = n - 1','n = n * 10')
    elif i==8:
        title='Deck grid'; code=seq(assign('x',0),loop('i',1,n,loop('j',0,'i',line('x += j + 1'))),out('x')); ans=sum(j+1 for k in range(1,n) for j in range(k))
    elif i==9:
        title='Launch manifest'; kind='order'; prompt='Arrange the algorithm to reverse the digits of a positive integer.'; options,ans=order('Initialize reverse to zero','While n is positive, extract its last digit using remainder by 10','Multiply reverse by 10 and add the digit','Remove the last digit of n using integer division by 10; repeat the loop','Display reverse after the loop')
    elif i==10:
        title='Storm supplies'; prompt=f'A ship has {a*b*10} gold. It spends {a*10} gold on repairs and divides the rest equally among {b} crew members. How much does each receive, rounded down to a whole coin?'; ans=(a*b*10-a*10)//b
    elif i==11:
        title='Broken loop'; x=[a,b,n,a+b,n+2]; kind='choice'; prompt='Fill the blank to add the second and fourth elements of the array.'; code=seq(arr('v',x),out('v[1] + v[___]')); options,ans=choices(3,2,4,0)
    elif i==12:
        title='Wave checksum'; x=[a,b,n,a+3,b+1,n-1]; code=seq(arr('v',x),assign('s',0),loop('i',0,len(x)-1,block('if','v[i] < v[i+1]',line('s += v[i]'))),out('s')); ans=sum(u for u,v in zip(x,x[1:]) if u<v)
    elif i==13:
        title='Volcano cargo'; word=rng.choice(['abacaba','banana','coconut','seashell']); ch=rng.choice(sorted(set(word))); prompt=f'In the string "{word}", count occurrences of the character "{ch}" at even zero-based indices only.'; v=word[::2].count(ch); kind='choice'; options,ans=choices(v,v+1,v+2,v+3)
    elif i==14:
        title='Lava steps'; kind='order'; prompt='Arrange a trial division algorithm to test whether an integer n >= 2 is prime.'; options,ans=order('Start with divisor d = 2','While d is less than n, test whether n is divisible by d','If divisible, return not prime; otherwise increment d and repeat','If the loop ends without a divisor, return prime')
    elif i==15:
        title='Search the coast'; kind='order'; prompt='Arrange a linear search that returns the last occurrence of a target, or -1 if absent.'; options,ans=order('Initialize result to -1','Traverse the array from index zero to the last index','Whenever the element matches the target, store its index in result and continue','Return result after traversal')
    elif i==16:
        title='Reef repair'; kind='choice'; prompt='The loop should stop when x becomes zero or negative. Which replacement update guarantees termination for positive x?'; code=seq(assign('x',n),block('while','x > 0',line('x += 2'))); options,ans=choices('x -= 2','x += 2','x *= 2','x += 0')
    elif i==17:
        title='Phantom stack'; prompt=f'An empty stack receives push({a}), push({b}), pop(), push({n}), push({a+b}), pop(), push({n+1}), pop(). What is the sum of the two remaining elements?'; ans=a+n
    elif i==18:
        title='Navigation procedure'; kind='choice'; x=sorted(rng.sample(range(1,50),n+3)); target=x[-1]; lo=0;hi=len(x)-1; count=0
        while lo<=hi:
            mid=(lo+hi)//2; count+=1
            if x[mid]==target: break
            if x[mid]<target: lo=mid+1
            else: hi=mid-1
        prompt=f'Binary search for {target} in {x}. Use inclusive bounds, floor midpoint, and count one comparison per midpoint visited. How many midpoint visits?'; options,ans=choices(count,count-1,count+1,count+2)
    elif i==19:
        title='Tidal pattern'; code=seq(assign('s',0),loop('i',1,n+1,loop('j',1,'i + 1',block('if','(i + j) % 2 == 0',line('s += j')))),out('s')); ans=sum(j for k in range(1,n+1) for j in range(1,k+1) if (k+j)%2==0)
    elif i==20:
        title='Kraken tentacle I'; word=rng.choice(['pirate','kraken','anchor','ocean']); prompt=f'A program should collect even-indexed characters of "{word}" first and then odd-indexed characters, preserving order in each group. It incorrectly outputs "{word[1::2]+word[::2]}". Select the corrected output.'; v=word[::2]+word[1::2]; kind='choice'; options,ans=choices(v,word[1::2]+word[::2],v[::-1],v+'x')
    elif i==21:
        title='Kraken tentacle II'; kind='choice'; prompt='A palindrome test compares left and right characters and advances left by one after a match. Which update must also occur after every match?'; options,ans=choices('Decrease right by one','Increase right by one','Reset right to the last index','Leave right unchanged')
    elif i==22:
        title='Kraken tentacle III'; x=[a,b,n,a+b+n,a+b+n,a]; kind='choice'; prompt=f'An algorithm sorts {x} in descending order, then returns index 1 to find the second largest distinct value. Why is this incorrect?'; options,ans=choices('The largest value occurs twice; skip all copies of it before returning the next value','Descending order puts the smallest value first','The first element must always be discarded before sorting','Duplicates never affect the second largest distinct value')
    elif i==23:
        title='Kraken tentacle IV'; prompt=f'A recursive function returns 1 when k = 0; otherwise it returns k + f(k-1). What is f({n})?'; v=1+n*(n+1)//2; kind='choice'; options,ans=choices(v,v-1,v+n,v+n+1)
    elif i==24:
        title='Kraken tentacle V'; x=[a,b,n,a,b,n,a]; prompt=f'Count pairs of distinct positions i < j with equal values in {x}. Count each pair once.'; ans=sum(u==v for j,v in enumerate(x) for u in x[:j])
    elif i==25:
        title='Kraken tentacle VI'; x=rng.sample(range(1,20),n); prompt=f'Bubble sort sorts {x} in ascending order by swapping adjacent elements only when the left is greater. How many swaps are needed?'; ans=sum(u>v for j,v in enumerate(x) for u in x[:j])
    elif i==26:
        title='Kraken tentacle VII'; kind='choice'; prompt='In Euclid’s GCD algorithm, a and b are positive initially. Fill the missing update so that each iteration preserves the GCD.'; code=seq(assign('a',a*b),assign('b',b*n),block('while','b != 0',seq(assign('r','a % b'),line('a = b'),line('b = ___'))),out('a')); options,ans=choices('r','a','b','0')
    elif i==27:
        title='Kraken tentacle VIII'; x=[a,b,n,a+1,b+1,n+1]; target=a+b; prompt=f'How many pairs of distinct indices i < j in {x} have sum {target}? Count each pair once, even if values repeat.'; ans=sum(u+v==target for j,v in enumerate(x) for u in x[:j])
    elif i==28:
        title='Kraken tentacle IX'; x=[[rng.randint(1,9) for _ in range(3)] for _ in range(3)]; prompt=f'Given the 3 by 3 matrix {x}, find the sum of all entries whose row index plus column index is even (zero-based).'; ans=sum(x[r][c] for r in range(3) for c in range(3) if (r+c)%2==0)
    else:
        title='Skull Crown'; kind='order'; prompt='Arrange the algorithm to count positive integers in an array whose digit sum is even.'; options,ans=order('Initialize count to zero','For each positive integer, copy it to n and reset digit sum to zero','While n is positive, add its last digit to digit sum and remove that digit using integer division','If digit sum is even, increment count; continue with the next integer','Display count after all integers are processed')
    if options: rng.shuffle(options)
    return {'id':i,'difficulty':difficulty(i),'title':title,'prompt':prompt,'code':code,'kind':kind,'options':options,'answer':ans,'island':ISLANDS[island(i)]}

def correct(q,answer):
    if q['kind']=='number': return isinstance(answer,str) and answer.strip()==str(q['answer'])
    return answer==q['answer']
