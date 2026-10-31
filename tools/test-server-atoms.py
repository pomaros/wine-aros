#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Test global/user atom semantics with pinned Wine NLS on HOST."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve()
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit candidate before testing')
files=[source/'dlls/ntdll/aros'/name for name in ['server_atoms.c','server_atoms.h','tests/server_atoms.c','tests/server-atoms-layout.c']]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
result={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),'inputs':{str(f):sha(f) for f in files},'commands':[], 'tool_sha256':sha(Path(__file__).resolve()), 'host_compiler':subprocess.check_output(['clang','--version'],text=True).splitlines()[0]}
result['nls_sha256']=sha(source/'nls/l_intl.nls')
result['wine_headers']={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}
out.mkdir(parents=True)
try:
 commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined',str(files[0]),str(files[2]),'-o',str(out/'test')],[str(out/'test'),str(source/'nls/l_intl.nls')]]
 for i,cmd in enumerate(commands):
  run=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
  (out/f'step-{i}.log').write_text(run.stdout+run.stderr)
  result['commands'].append({'argv':cmd,'exit':run.returncode})
  if run.returncode or run.stderr:raise RuntimeError(f'step {i} failed or emitted diagnostics')
  if i==1 and run.stdout.count('PASS ')!=4:raise RuntimeError('missing workload markers')
 if result['wine_headers']!={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}:raise RuntimeError('headers changed')
 if result['inputs']!={str(f):sha(f) for f in files}:raise RuntimeError('inputs changed')
 result['test_sha256']=sha(out/'test')
 result['result']='HOST_PASS_NOT_AROS_EXECUTION'

except Exception as error:result['error']=str(error)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'result':result['result'],'error':result.get('error')}))
raise SystemExit(result['result']=='FAIL')
