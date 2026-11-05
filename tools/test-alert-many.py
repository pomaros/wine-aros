#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""HOST copied thread-alert array validation/fragment lifetime and ARM64 assembly; not execution."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve();backend=source/'dlls/ntdll/aros'
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit source before recording evidence')
out.mkdir(parents=True)
files=[backend/n for n in ['alert_many.c','alert_many.h','name.c','name.h','tests/alert-many.c','dispatch_arm64.S']]+[Path(__file__).resolve()]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
x={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),
   'inputs':{str(f):sha(f) for f in files},'commands':[]}
try:
    commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined',
               str(files[0]),str(files[2]),str(files[4]),'-o',str(out/'test')],[str(out/'test')],
              ['clang','--target=aarch64-unknown-aros','-DWCON_RESTRICTED_API=35','-DWCON_UNIX_HELPERS',
               '-DWCON_NET_BSP','-DWCON_NAMED_EVENTS','-c',str(files[5]),'-o',str(out/'dispatcher.o')]]
    for i,cmd in enumerate(commands):
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        (out/f'step-{i}.log').write_text(r.stdout+r.stderr);x['commands'].append({'argv':cmd,'exit':r.returncode})
        if r.returncode or r.stderr:raise RuntimeError(f'step{i} failed')
        if i==1 and r.stdout.count('PASS_NOT_EXECUTED')!=2:raise RuntimeError('missing workload verdicts')
    if x['inputs']!={str(f):sha(f) for f in files}:raise RuntimeError('inputs changed')
    x['result']='HOST_ALERT_MANY_PASS_NOT_EXECUTED'
except Exception as e:x['error']=str(e)
(out/'result.json').write_text(json.dumps(x,indent=2)+'\n');print(x['result'],x.get('error',''))
raise SystemExit(x['result']=='FAIL')
