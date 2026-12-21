#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare repeated runs. Supply any number of independent results per side."""
from measure import SIZES,payload,digest,check
from pathlib import Path
from statistics import median
import argparse,json

def read(path):
    rows=json.loads(path.read_text())
    check([r['prompt'] for r in rows]==list(SIZES),'Wrong order or incomplete run')
    for n,r in zip(SIZES,rows):
        check(r['request']==digest(payload(n)) and r['output']==8,'Unmatched request')
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for side in ('before','after'):
        p.add_argument('--'+side,required=True,nargs='+',type=Path)
    args=p.parse_args()
    a,b=([read(path) for path in files] for files in [args.before,args.after])
    print('Runs',len(a),'vs',len(b))
    print('Tokens    Prompt A    Prompt B    Saved %   Expert GB A   Expert GB B   Output hash')
    for i,n in enumerate(SIZES):
        def mid(rows,k):
            return median(r[i][k] for r in rows)
        x,y=mid(a,'prefill'),mid(b,'prefill')
        print('%6d %11.3f %11.3f %10.1f %13.3f %13.3f    %s'%(
            n,x,y,100*(1-y/x),mid(a,'bytes')/1e9,mid(b,'bytes')/1e9,
            'same' if len({r[i]['answer'] for r in a+b})==1 else 'DIFF'))
    for k in ('prefill','decode','wall','bytes'):
        x,y=[median(sum(r[k] for r in run) for run in v) for v in (a,b)]
        print(k,round(x,4),round(y,4),'reduction %.2f%%'%(100*(1-y/x)))
if __name__=='__main__':
    main()
