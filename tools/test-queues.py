#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Test thread queues, input ownership, actual native waits and retirement failures on HOST; optionally compile for AROS."""
import argparse,hashlib,json,subprocess,re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
p.add_argument('--sdk',type=Path);p.add_argument('--cross',type=Path)
p.add_argument('--windows-clang',type=Path,required=True)
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve()
if out.exists():p.error('fresh output required')
if bool(a.sdk)!=bool(a.cross):p.error('--sdk and --cross must be supplied together')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit the Wine candidate before recording evidence')
files=[source/'dlls/ntdll/aros'/name for name in ['server_queue.c','server_queue.h','tests/server_queue.c','tests/server-queue-layout.c','server_desktop.c','server_desktop.h','server_winstation.c','server_winstation.h','server_shared.c','server_shared.h','thread.c','thread.h','namespace.c','namespace.h','object.c','object.h','section.c','section.h','file.c','file.h','image_info.c','image_info.h','name.h','server_atoms.h','server_session.h','server_user.c','server_user.h','server_classes.c','server_classes.h','server_atoms.c','event.c','event.h','wait.c','wait.h','tests/server_desktop.c']]
files += [source/'dlls/ntdll/aros'/n for n in ['server_properties.c','server_properties.h']]
files.extend(source/'dlls/ntdll/aros'/n for n in ['server_region.h','server_region.c'])
extra_sources=[f for f in files[4:] if f.suffix=='.c' and f.parent.name!='tests']
files.append(source/'dlls/ntdll/aros/waitable.h')
files.append(source/'dlls/ntdll/aros/tests/user-provider.h')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
result={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),'inputs':{str(f):sha(f) for f in files},'commands':[], 'tool_sha256':sha(Path(__file__).resolve()), 'host_compiler':subprocess.check_output(['clang','--version'],text=True).splitlines()[0]}
result['nls_sha256']=sha(source/'nls/l_intl.nls')
result['driver_constant_sources']={}
for relative in ['server/queue.c','dlls/win32u/message.c']:
 f=source/relative
 if not re.search(r'#define\s+QS_DRIVER\s+0x80000000\b',f.read_text()):p.error('changed private QS_DRIVER constant: '+relative)
 result['driver_constant_sources'][relative]=sha(f)
result['wine_headers']={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}
result['windows_compiler_sha256']=sha(a.windows_clang.resolve())
out.mkdir(parents=True)
try:
 commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined',str(files[0]),*[str(f) for f in extra_sources],str(files[2]),'-o',str(out/'test')],[str(out/'test'),str(source/'nls/l_intl.nls')],[str(a.windows_clang.resolve()),'--target=aarch64-windows-gnu','-fsyntax-only','-Werror','-I'+str(source/'include'),'-I'+str(source/'include/msvcrt'),str(files[3])]]
 if a.sdk:
  sdk=a.sdk.resolve();cross=a.cross.resolve()
  result['cross_sha256']=sha(cross)
  result['sdk_headers']={str(f):sha(f) for f in sorted((sdk/'include').rglob('*')) if f.is_file()}
  result['sdk_metadata']=json.loads((sdk.parents[3]/'vm-build-environment.json').read_text())
  for f in [files[0],*extra_sources]:
   commands.append([str(cross),'--target=aarch64-unknown-aros','-O2','-Wall','-Wextra','-Werror','-mcmodel=large','-ffreestanding','-isystem',str(sdk/'include/aros/stdc'),'-isystem',str(sdk/'include'),'-c',str(f),'-o',str(out/(f.stem+'-aros.o'))])
 for i,cmd in enumerate(commands):
  run=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
  (out/f'step-{i}.log').write_text(run.stdout+run.stderr)
  result['commands'].append({'argv':cmd,'exit':run.returncode})
  if run.returncode or run.stderr:raise RuntimeError(f'step {i} failed or emitted diagnostics')
  if i==1 and run.stdout.count('PASS ')!=11:raise RuntimeError('missing workload markers')
 if result['wine_headers']!={str(f):sha(f) for f in sorted((source/'include').rglob('*')) if f.is_file()}:raise RuntimeError('headers changed')
 if result['inputs']!={str(f):sha(f) for f in files}:raise RuntimeError('inputs changed')
 result['test_sha256']=sha(out/'test')
 if a.sdk:result['aros_objects_sha256']={f.stem:sha(out/(f.stem+'-aros.o')) for f in [files[0],*extra_sources]}
 result['result']='HOST_PASS_AROS_OBJECT_NOT_EXECUTED' if a.sdk else 'HOST_PASS_NOT_EXECUTED'
except Exception as error:result['error']=str(error)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'result':result['result'],'error':result.get('error')}))
raise SystemExit(result['result']=='FAIL')
