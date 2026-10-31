#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Test server wire codec on HOST and compile its real Wine PE layouts."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve()
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit candidate before testing')
files=[source/'dlls/ntdll/aros'/name for name in ['server_wire.c','server_wire.h','tests/server_wire.c','server_guest.h','tests/server_layout.c']]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
result={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),'inputs':{str(f):sha(f) for f in files},'commands':[], 'tool_sha256':sha(Path(__file__).resolve()), 'host_compiler':subprocess.check_output(['clang','--version'],text=True).splitlines()[0]}
result['wine_headers']={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}
out.mkdir(parents=True)
try:
 commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined',str(files[0]),str(files[2]),'-o',str(out/'test')],[str(out/'test')]]
 llvm=Path('/opt/homebrew/opt/llvm/bin')
 common=[str(llvm/'clang'),'--target=aarch64-windows','-Wall','-Wextra','-Werror','-ffreestanding','-I'+str(source/'include'),'-I'+str(source/'include/msvcrt'),'-c']
 commands += [common+[str(files[0]),'-o',str(out/'wire-pe.obj')],common+[str(files[4]),'-o',str(out/'layout-pe.obj')]]
 commands.append([str(llvm/'llvm-readobj'),'--file-headers',str(out/'wire-pe.obj'),str(out/'layout-pe.obj')])
 result['pe_compiler_sha256']=sha(llvm/'clang')
 result['pe_inspector_sha256']=sha(llvm/'llvm-readobj')
 for i,cmd in enumerate(commands):
  run=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
  (out/f'step-{i}.log').write_text(run.stdout+run.stderr)
  result['commands'].append({'argv':cmd,'exit':run.returncode})
  if run.returncode or run.stderr:raise RuntimeError(f'step {i} failed or emitted diagnostics')
  if i==1 and run.stdout.count('PASS ')!=4:raise RuntimeError('missing workload markers')
  if i==4 and run.stdout.count('IMAGE_FILE_MACHINE_ARM64')!=2:raise RuntimeError('wrong PE object machine')
 if result['wine_headers']!={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}:raise RuntimeError('headers changed')
 if result['inputs']!={str(f):sha(f) for f in files}:raise RuntimeError('inputs changed')
 result['test_sha256']=sha(out/'test')
 result['pe_objects']={name:sha(out/name) for name in ['wire-pe.obj','layout-pe.obj']}
 result['result']='HOST_PASS_PE_OBJECTS_NOT_EXECUTED'

except Exception as error:result['error']=str(error)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'result':result['result'],'error':result.get('error')}))
raise SystemExit(result['result']=='FAIL')
