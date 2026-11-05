#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""HOST WoW64 TEB/context serialization and pinned Windows layouts; no thread execution."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--windows-clang',type=Path,required=True)
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve();backend=source/'dlls/ntdll/aros'
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit source before recording evidence')
out.mkdir(parents=True)
files=[backend/n for n in ['wow64_teb.c','wow64_teb.h','tests/wow64-teb.c','tests/wow64-teb-layout.c']]
files += [Path(__file__).resolve(),a.windows_clang.resolve()]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
x={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),
   'inputs':{str(f):sha(f) for f in files},'commands':[]}
x['wine_headers']={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}
try:
    commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined',
               str(files[0]),str(files[2]),'-o',str(out/'test')],[str(out/'test')]]
    for target in ['i686-w64-windows-gnu','aarch64-w64-windows-gnu']:
        commands.append([str(a.windows_clang.resolve()),'--target='+target,'-Werror','-fsyntax-only',
                         '-I'+str(source/'include'),'-I'+str(source/'include/msvcrt'),str(files[3])])
    for i,cmd in enumerate(commands):
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        (out/f'step-{i}.log').write_text(r.stdout+r.stderr);x['commands'].append({'argv':cmd,'exit':r.returncode})
        if r.returncode or r.stderr:raise RuntimeError(f'step{i} failed')
        if i==1 and r.stdout.count('PASS_NOT_EXECUTED')!=2:raise RuntimeError('missing workload verdicts')
    if x['inputs']!={str(f):sha(f) for f in files}:raise RuntimeError('inputs changed')
    if x['wine_headers']!={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}:raise RuntimeError('headers changed')
    x['result']='HOST_WOW64_TEB_PASS_NOT_EXECUTED'
except Exception as e:x['error']=str(e)
(out/'result.json').write_text(json.dumps(x,indent=2)+'\n');print(x['result'],x.get('error',''))
raise SystemExit(x['result']=='FAIL')
