#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""HOST typed Unix-helper query/transfer checks and ARM64 assembly, not guest execution."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
source=a.wine.resolve();out=a.out.resolve();backend=source/'dlls/ntdll/aros'
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit source before recording evidence')
out.mkdir(parents=True)
files=[backend/x for x in ['unixlib.c','unixlib.h','tests/unixlib.c','dispatch_arm64.S']]+[Path(__file__).resolve()]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
x={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),'inputs':{str(f):sha(f) for f in files},'commands':[]}
try:
    commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined',str(files[0]),str(files[2]),'-o',str(out/'test')],[str(out/'test')]]
    for enabled in [False,True]:commands.append(['clang','--target=aarch64-unknown-aros','-DWCON_RESTRICTED_API=35',*(['-DWCON_UNIX_HELPERS'] if enabled else []),'-c',str(files[3]),'-o',str(out/('enabled.o' if enabled else 'disabled.o'))])
    commands.append(['clang','--target=aarch64-unknown-aros','-DWCON_RESTRICTED_API=35','-DWCON_UNIX_HELPERS','-DWCON_NET_BSP','-c',str(files[3]),'-o',str(out/'network.o')])
    for i,cmd in enumerate(commands):
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=60);(out/f'step-{i}.log').write_text(r.stdout+r.stderr);x['commands'].append({'argv':cmd,'exit':r.returncode})
        if r.returncode or r.stderr:raise RuntimeError(f'step{i} failed')
        if i==1 and 'HOST_UNIX_QUERY_PASS_NOT_EXECUTED' not in r.stdout:raise RuntimeError('missing workload verdict')
    if x['inputs']!={str(f):sha(f) for f in files}:raise RuntimeError('inputs changed')
    x.update(result='HOST_UNIX_PROTOCOL_PASS_NOT_EXECUTED',objects={f.name:sha(f) for f in [out/'test',out/'enabled.o',out/'disabled.o',out/'network.o']})
except Exception as e:x['error']=str(e)
(out/'result.json').write_text(json.dumps(x,indent=2)+'\n');print(x['result'],x.get('error',''));raise SystemExit(x['result']=='FAIL')
