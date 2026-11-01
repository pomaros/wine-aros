#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Verify native region algebra on HOST; optional AROS object build is not runtime acceptance."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
p.add_argument('--sdk',type=Path);p.add_argument('--cross',type=Path)
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve()
if out.exists():p.error('fresh output required')
if bool(a.sdk)!=bool(a.cross):p.error('--sdk and --cross required together')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('Wine candidate must be committed')
base=source/'dlls/ntdll/aros';files=[base/x for x in ['server_region.c','server_region.h','tests/server_region.c','tests/server-region-alloc.h']]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
d={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),'inputs':{str(f):sha(f) for f in files},'tool_sha256':sha(Path(__file__).resolve()),'commands':[]}
out.mkdir(parents=True)
flags=['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined']
commands=[flags+['-include',str(files[3]),'-c',str(files[0]),'-o',str(out/'regions.o')],flags+[str(out/'regions.o'),str(files[2]),'-o',str(out/'test')],[str(out/'test')]]
if a.sdk:
 sdk=a.sdk.resolve();cross=a.cross.resolve();d['cross_sha256']=sha(cross);d['sdk_metadata']=json.loads((sdk.parents[3]/'vm-build-environment.json').read_text())
 d['sdk_headers']={str(f):sha(f) for f in sorted((sdk/'include').rglob('*')) if f.is_file()}
 commands.append([str(cross),'--target=aarch64-unknown-aros','-O2','-Wall','-Wextra','-Werror','-mcmodel=large','-ffreestanding','-isystem',str(sdk/'include/aros/stdc'),'-isystem',str(sdk/'include'),'-c',str(files[0]),'-o',str(out/'regions-aros.o')])
try:
 for i,cmd in enumerate(commands):
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=60);(out/f'step-{i}.log').write_text(r.stdout+r.stderr);d['commands'].append({'argv':cmd,'exit':r.returncode})
  if r.returncode or r.stderr:raise RuntimeError(f'step{i} failed or emitted diagnostics')
  if i==2 and r.stdout.count('PASS ')!=2:raise RuntimeError('missing region markers')
 assert d['inputs']=={str(f):sha(f) for f in files}
 d['test_sha256']=sha(out/'test')
 if a.sdk:d['aros_object_sha256']=sha(out/'regions-aros.o')
 d['result']='HOST_PASS_AROS_OBJECT_NOT_EXECUTED' if a.sdk else 'HOST_PASS_NOT_EXECUTED'
except Exception as e:d['error']=str(e)
(out/'result.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({'result':d['result'],'error':d.get('error')}));raise SystemExit(d['result']=='FAIL')
