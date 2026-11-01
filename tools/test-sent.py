#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Sanitize the Wine sent-message adapter against the original Native broker; no Windows execution."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('wine','provider','out','windows-clang'):p.add_argument('--'+n,type=Path,required=True)
for n in ('sdk','cross'):p.add_argument('--'+n,type=Path)
a=p.parse_args();wine=a.wine.resolve();provider=a.provider.resolve();out=a.out.resolve()
assert bool(a.sdk)==bool(a.cross)
assert not subprocess.check_output(['git','status','--porcelain'],cwd=wine),'clean Wine candidate required'
out.mkdir(parents=True,exist_ok=False)
code=wine/'dlls/ntdll/aros';native=provider/'src/user';host=Path(shutil.which('clang')).resolve()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
files=[code/'server_sent.c',code/'server_sent.h',code/'tests/server_sent.c',code/'tests/server-sent-layout.c',
       provider/'src/clipboard/service.h',*[native/n for n in ('identity.c','identity.h','messages.c','messages.h','request.h','message-request.h')],
       wine/'include/wine/server_protocol.h',Path(__file__).resolve(),host,a.windows_clang.resolve()]
r={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=wine,text=True).strip(),
   'provider_dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=provider)),
   'inputs':{str(f):sha(f) for f in files},'commands':[]}
def run(cmd):
 cmd=[str(x) for x in cmd];v=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
 r['commands'].append({'argv':cmd,'exit':v.returncode,'stdout':v.stdout,'stderr':v.stderr});v.check_returncode();return v
try:
 run([host,'-std=c11','-Wall','-Wextra','-Werror','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer',
      '-iquote',provider/'src/clipboard',code/'server_sent.c',code/'tests/server_sent.c',native/'identity.c',native/'messages.c','-o',out/'test'])
 v=run([out/'test']);assert v.stdout=='PASS sent wire ownership=1 fifo=1 nested=1 early=1 masks=1 timeout=1 cancel=1 stale=1 teardown=1\n'
 run([a.windows_clang.resolve(),'--target=aarch64-windows-gnu','-fsyntax-only','-Werror','-I'+str(wine/'include'),
      '-I'+str(wine/'include/msvcrt'),'-MD','-MF',out/'layout.d',code/'tests/server-sent-layout.c'])
 deps=[out/'layout.d']
 if a.sdk:
  sdk=a.sdk.resolve();cross=a.cross.resolve();r['inputs'][str(cross)]=sha(cross)
  run([cross,'--target=aarch64-unknown-aros','-O2','-Wall','-Wextra','-Werror','-mcmodel=large','-ffreestanding',
       '-isystem',sdk/'include/aros/stdc','-isystem',sdk/'include','-iquote',provider/'src/clipboard',
       '-MD','-MF',out/'aros.d','-c',code/'server_sent.c','-o',out/'sent.o'])
  deps.append(out/'aros.d');r['aros_object_sha256']=sha(out/'sent.o')
 for dep in deps:
  for n in dep.read_text().replace('\\\n','').split(': ',1)[1].split():
   f=Path(n);r['inputs'][str(f)]=sha(f)
 for n,digest in r['inputs'].items():assert sha(Path(n))==digest,n
 r['test_sha256']=sha(out/'test');r['result']='HOST_PASS_AROS_OBJECT_NOT_EXECUTED' if a.sdk else 'HOST_PASS_NOT_AROS'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result']);raise SystemExit(r['result']=='FAIL')
