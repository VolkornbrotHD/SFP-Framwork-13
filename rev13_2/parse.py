import re,glob,csv
def sexp(s):
    st=[[]]
    for t in re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+',s):
        if t=='(':st.append([])
        elif t==')':x=st.pop();st[-1].append(x)
        else:st[-1].append(t[1:-1] if t[0]=='"' else t)
    return st[0][0]
def walk(n,k):
    if isinstance(n,list):
        if n and n[0]==k:yield n
        for c in n:yield from walk(c,k)
def symbols(f):
    out={}
    for s in sexp(open(f).read())[1:]:
        if isinstance(s,list) and s[0]=='symbol':
            out[s[1]]=[(next(walk(p,'number'))[1],next(walk(p,'name'))[1],p[1]) for p in walk(s,'pin')]
    return out
def pads(f):
    return {p[1]:(float(next(walk(p,'at'))[1]),float(next(walk(p,'at'))[2]),float(next(walk(p,'size'))[1])) for p in walk(sexp(open(f).read()),'pad')}
