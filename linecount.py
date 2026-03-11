#!/usr/bin/env python3
"""linecount - Count lines across files. Zero deps."""
import sys,os
def main():
    paths=sys.argv[1:] or ['.']
    ext=None
    if '--ext' in sys.argv:ext=sys.argv[sys.argv.index('--ext')+1];paths=[a for a in paths if a!='--ext' and a!=ext]
    total=0;files=0
    results=[]
    for p in paths:
        if os.path.isdir(p):
            for r,_,fs in os.walk(p):
                for f in fs:
                    if ext and not f.endswith(ext):continue
                    fp=os.path.join(r,f)
                    try:n=sum(1 for _ in open(fp));results.append((n,fp));total+=n;files+=1
                    except:pass
        elif os.path.isfile(p):
            n=sum(1 for _ in open(p));results.append((n,p));total+=n;files+=1
    results.sort(reverse=True)
    for n,fp in results[:20]:print(f'{n:>8,}  {fp}')
    if len(results)>20:print(f'  ... and {len(results)-20} more')
    print(f'\nTotal: {total:,} lines in {files} files')
if __name__=='__main__':main()
