"""Offline compiler check for generated output puzzles, not a runtime dependency."""
import sys, subprocess, tempfile, math, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from questions import question, TOTAL

def main(seeds=1):
    count=0
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        for seed in range(seeds):
            for route in ('safe','risky'):
                for i in range(TOTAL):
                    qs=[question(i,seed,l,route) for l in ('python','c','java')]
                    if not qs[0]['code']: continue
                    for lang,q in zip(('python','c','java'),qs):
                        code=q['code']; expected=str(q['answer'])
                        # Repair intentional errors before executing; test the repaired code,
                        # not the incorrect choices (some intentionally loop forever).
                        import re
                        if i==1:
                            code=code.replace('___',q['answer'])
                            a=int(re.search(r'x = (\d+)',code)[1]); b=int(re.search(r'x \+= (\d+)',code)[1]); expected=str(a+b if a%2==0 else a)
                        elif i==5:
                            lines=code.splitlines(); lines[0]=q['answer']+('' if lang=='python' else ' {'); code='\n'.join(lines)
                            n=int(re.search(r'(?:range\(1, (\d+)\)|i<=(\d+))',q['answer'])[1 if lang=='python' else 2])-(lang=='python')
                            expected=''.join(map(str,range(1,n+1)))
                        elif i==7:
                            n=int(re.search(r'n = (\d+)',code)[1]); code=code.replace('n = n % 10',q['answer']); expected=str(sum(map(int,str(n))))
                        elif i==11:
                            vals=list(map(int,re.search(r'[\[{]([\d, ]+)[\]}]',code)[1].split(','))); code=code.replace('___',q['answer']); expected=str(vals[1]+vals[3])
                        elif i==16:
                            code=code.replace('x += 2',q['answer']); code+='\n'+('print(x)' if lang=='python' else 'System.out.println(x);' if lang=='java' else 'printf("%d", x);'); x=int(re.search(r'x = (\d+)',code)[1]); expected=str(-(x%2))
                        elif i==26:
                            a=int(re.search(r'a = (\d+)',code)[1]); b=int(re.search(r'b = (\d+)',code)[1]); code=code.replace('___',q['answer']); expected=str(math.gcd(a,b))
                        elif q['kind'] not in ('number','choice'): continue
                        if lang=='python': cmd=[sys.executable,'-c',code]
                        elif lang=='c':
                            (root/'main.c').write_text('#include <stdio.h>\nint main(void){\n'+code+'\nreturn 0;\n}')
                            subprocess.run(['gcc','-std=c11','-Wall','-Werror',str(root/'main.c'),'-o',str(root/'main')],check=True,capture_output=True)
                            cmd=[str(root/'main')]
                        else:
                            (root/'Main.java').write_text('public class Main { public static void main(String[] args) {\n'+code+'\n}}')
                            subprocess.run(['javac',str(root/'Main.java')],check=True,capture_output=True)
                            cmd=['java','-cp',str(root),'Main']
                        got=subprocess.check_output(cmd,text=True,timeout=5).strip()
                        assert ''.join(got.split())==expected,(i,lang,seed,got,expected)
                        count+=1
    print(f'{count} generated snippets executed and matched answer keys')
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--seeds',type=int,default=1); main(parser.parse_args().seeds)
