#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Single-slot NInfer transfer benchmark. Inputs are deterministic synthetic token IDs."""
from pathlib import Path
import argparse,contextlib,fcntl,hashlib,http.client,json,os,random,time
SIZES=(8,9,128,1024,2048,2049,8193,12297,16393,65496)

def payload(n):
    rng=random.Random(7153027+n)
    ids=[rng.randrange(500,45000) for _ in range(n)]
    return json.dumps(dict(prompt=ids,temperature=0.0,n_predict=8,return_tokens=True,
                           stream=False,cache_prompt=True)).encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def check(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def call(path,body=None):
    c=http.client.HTTPConnection('127.0.0.1',11437,timeout=180)
    try:
        c.request('GET' if body is None else 'POST','/'+path,body,
                  headers={'Content-Type':'application/json'})
        f=c.getresponse()
        check(f.status==200,f'{path} returned HTTP {f.status}')
        return json.load(f)
    finally:
        c.close()

def idle():
    s=call('stats')
    req=s['requests']
    check(all(req[k]==0 for k in ('running','waiting','admitted')),'Another request is active')
    return s

def measure():
    props=call('props')
    check(props.get('model_alias')=='gemma4-trial' and props.get('total_slots')==1 and
          props['default_generation_settings']['n_ctx']==65536,'Expect one gemma4-trial 65536 slot')
    previous=idle()
    # NInfer issues its own warm-up before opening the listening socket.
    warm=(previous['tokens']['computed_prefill'],previous['tokens']['committed_decode'])
    check(warm==(14,4),'Expected a fresh engine with the standard 14-input, 4-output warm-up')
    data=[]
    for n in SIZES:
        request=payload(n)
        before=idle()
        check(previous['tokens']==before['tokens'],'Concurrent work detected')
        t=time.monotonic()
        reply=call('completion',request)
        elapsed=time.monotonic()-t
        after=idle()
        def delta(a,b):
            return after[a][b]-before[a][b]
        answers=reply['tokens']
        check(len(answers)==8 and delta('tokens','committed_decode')==8 and
              delta('tokens','computed_prefill')==n and reply['tokens_evaluated']==n,
              f'Unexpected token count at {n}. Discard this pass')
        tm=reply['timings']
        r=dict(id='n'+str(n),request=digest(request),
               answer=digest(json.dumps(answers,sort_keys=True).encode()),prompt=n,
               output=len(answers),prefill=tm['prompt_ms']/1000,
               decode=tm['predicted_ms']/1000,wall=round(elapsed,5),
               bytes=delta('experts','transferred_bytes'),route=delta('experts','routes'))
        data.append(r)
        print(n,round(r['prefill'],3),'s prompt,',round(r['bytes']/1e9,2),'GB experts',flush=True)
        previous=after
    return data

def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,help='new JSON result filename')
    args=parser.parse_args()
    os.umask(0o077)
    check(not args.output.exists(),'The output file must be new')
    lock=Path.home()/'.local/share/lucy-admin/gpu-operation.lock'
    with contextlib.ExitStack() as ctx:
        if lock.exists():
            check(not lock.is_symlink() and lock.is_file(),'Unknown GPU lock')
            file=ctx.enter_context(lock.open('r+'))
            fcntl.flock(file,fcntl.LOCK_EX|fcntl.LOCK_NB)
        rows=measure()
    with args.output.open('x') as fp:
        json.dump(rows,fp,indent=2)
        fp.write('\n')

if __name__=='__main__':
    run()
