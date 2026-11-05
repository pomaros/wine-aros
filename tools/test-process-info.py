#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Check owned process error-mode semantics on HOST and compile AROS/ARM64 objects."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
p.add_argument('--sdk',type=Path,required=True);p.add_argument('--cross',type=Path,required=True)
p.add_argument('--clang',type=Path,default=Path('/opt/homebrew/opt/llvm/bin/clang'))
a=p.parse_args();source=a.wine.resolve();out=a.out.resolve();sdk=a.sdk.resolve();cross=a.cross.resolve();clang=a.clang.resolve()
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('clean source required')
root=source/'dlls/ntdll/aros';files=[root/'process_info.c',root/'process_info.h',root/'tests/process-info.c',root/'dispatch_arm64.S',Path(__file__).resolve()]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
frozen={str(f):sha(f) for f in files};head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip();out.mkdir(parents=True)
r={'result':'FAIL','scope':__doc__,'source_commit':head,'commands':[]}
try:
 commands=[[str(clang),'-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-g','-MD','-MF',str(out/'host.d'),str(files[0]),str(files[2]),'-o',str(out/'test')],[str(out/'test')],
 [str(cross),'--target=aarch64-unknown-aros','-O2','-Wall','-Wextra','-Werror','-mcmodel=large','-ffreestanding','-isystem',str(sdk/'include/aros/stdc'),'-isystem',str(sdk/'include'),'-MD','-MF',str(out/'aros.d'),'-c',str(files[0]),'-o',str(out/'process-info-aros.o')],
 [str(clang),'--target=aarch64-w64-windows-gnu','-c',str(root/'dispatch_arm64.S'),'-o',str(out/'dispatch.o')]]
 for i,command in enumerate(commands):
  run=subprocess.run(command,capture_output=True,text=True,timeout=60);log=out/f'step-{i}.log';log.write_text(run.stdout+run.stderr);r['commands'].append({'argv':command,'exit':run.returncode,'log_sha256':sha(log)})
  if run.returncode:raise RuntimeError(f'step{i} failed')
  if i==1 and run.stdout!='HOST_PROCESS_ERROR_MODE_PASS_NOT_EXECUTED\n':raise RuntimeError('wrong HOST marker')
 for dep in ('host.d','aros.d'):
  for f in (out/dep).read_text().replace('\\\n','').split(': ',1)[1].split():
   path=Path(f).resolve(strict=True);frozen[str(path)]=sha(path)
 if frozen!={f:sha(Path(f)) for f in frozen}:raise RuntimeError('input changed')
 if subprocess.check_output(['git','status','--porcelain'],cwd=source) or head!=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip():raise RuntimeError('source changed')
 r.update(result='HOST_PASS_AROS_OBJECT_NOT_EXECUTED',input_hashes=frozen,compiler_sha256={str(x):sha(x) for x in (clang,cross)},objects_sha256={n:sha(out/n) for n in ('test','process-info-aros.o','dispatch.o')})
except Exception as error:r['error']=str(error)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'],r.get('error',''));raise SystemExit(r['result']=='FAIL')
