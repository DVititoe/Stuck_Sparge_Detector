"""Minimal S-expression reader/writer for KiCad files."""
import re
TOK = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')
class Sym(str): pass
def parse(text):
    stack=[[]]; pos=0
    while True:
        m=TOK.match(text,pos)
        if not m or m.end()==pos: break
        pos=m.end()
        if m.group(1): stack.append([])
        elif m.group(2): x=stack.pop(); stack[-1].append(x)
        elif m.group(3) is not None: stack[-1].append(re.sub(r'\\(.)', lambda k: {'n': '\n'}.get(k.group(1), k.group(1)), m.group(3)[1:-1]))
        else: stack[-1].append(Sym(m.group(4)))
    return stack[0]
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def dump(x, ind=0):
    if isinstance(x,list):
        if all(not isinstance(e,list) for e in x):
            return '('+' '.join(dump(e) for e in x)+')'
        out='('+' '.join(dump(e) for e in x if not isinstance(e,list))
        for e in x:
            if isinstance(e,list): out+='\n'+'\t'*(ind+1)+dump(e,ind+1)
        return out+'\n'+'\t'*ind+')'
    if isinstance(x,Sym): return str(x)
    if isinstance(x,bool): return 'yes' if x else 'no'
    if isinstance(x,(int,float)): return ('%.4f'%x).rstrip('0').rstrip('.') if isinstance(x,float) else str(x)
    return q(x)
def find(node,key): return [e for e in node if isinstance(e,list) and e and e[0]==key]
def symbols_in_lib(path):
    root=parse(open(path,encoding='utf-8').read())[0]
    return {e[1]:e for e in find(root,'symbol')}
