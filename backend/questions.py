ISLANDS=['Whispering Cove','Echo Ruins','Ember Isle','Phantom Reef','Skull Crown']
def question(i,v):
 k=[2,3,5][v%3]
 def cases(xs,fn,fmt=str): return [(fmt(x)+'\n',str(fn(x))) for x in xs]
 def arr(a): return str(len(a))+'\n'+' '.join(map(str,a))
 tasks=[
 ('Message in a bottle','Read one lowercase word. Print it reversed.',cases(['kraken','a','sails','abcde','xxyzz'],lambda s:s[::-1])),
 ('Rune counter',f'Read n (0–100000). Count positive integers up to n divisible by {k}.',cases([10,0,k-1,k,99999,42],lambda n:n//k)),
 ('Treasure ledger','Read n (1–1000) followed by n signed integers (absolute value ≤ 10000). Print their sum.',cases([[2,4,6],[-5],[-4,3,1],[0,0],[10000]*100],sum,arr)),
 ('Mirror of the deep','Read one lowercase word. Print YES if palindrome, otherwise NO.',cases(['level','ship','a','abba','abcba','abab'],lambda s:'YES' if s==s[::-1] else 'NO')),
 ('Volcano tribute',f'Read n (1–1000) and n signed integers. Count values divisible by {k}.',cases([[1,2,3,4,5,6],[-k,0,k,1],[1,1],[k]*20,[0]],lambda a:sum(x%k==0 for x in a),arr)),
 ('Phantom cargo','Read n (1–1000) and n signed integers. Print second largest distinct value, or NONE.',cases([[4,2,4,1],[7],[-3,-1,-2],[2,2,2],[99,98,97],[0,-1]],lambda a:sorted(set(a))[-2] if len(set(a))>1 else 'NONE',arr)),
 ('Signal flags','Read a lowercase word. Print its first non-repeating character, or NONE.',cases(['swiss','aabb','z','aabccd','abcabcx','zzzy'],lambda s:next((c for c in s if s.count(c)==1),'NONE'))),
 ('Reef navigation','Read n (1–1000) and n signed integers. Print maximum sum of a nonempty contiguous subarray.',cases([[1,-2,3,4,-1],[-5,-2,-9],[0],[1,2,3],[-1,0,-1],[10,-100,11]],lambda a:max(sum(a[x:y]) for x in range(len(a)) for y in range(x+1,len(a)+1)),arr)),
 ('Kraken lock',f'Read n (0–100000). Count unordered pairs of distinct positive integers a,b with a+b=n and both divisible by {k}.',cases([12,0,2*k,3*k,4*k,99999,100000],lambda n:max(0,(n//k-1)//2) if n%k==0 else 0)),
 ('Skull Crown','Read n (1–1000) and n signed integers. Print length of longest strictly increasing contiguous run.',cases([[1,2,1,3,4],[5],[4,3,2],[1,1,2,3],[1,2,3,4],[0,-1,0,1]],lambda a:max(y-x for x in range(len(a)) for y in range(x+1,len(a)+1) if all(a[t]<a[t+1] for t in range(x,y-1))),arr))]
 title,prompt,tests=tasks[i]
 return dict(id=i,island=ISLANDS[i//2],title=title,prompt=prompt,example=dict(input=tests[0][0],output=tests[0][1]),tests=tests)
