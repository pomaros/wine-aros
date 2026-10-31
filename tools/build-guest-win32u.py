#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Build genuine Wine GUI implementation objects for the isolated guest profile.
This is not a linked DLL or an execution qualification.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True)
p.add_argument('--generated-include',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--llvm-bin',type=Path,default=Path('/opt/homebrew/opt/llvm/bin'))
a=p.parse_args();wine=a.wine.resolve();out=a.out.resolve();generated=a.generated_include.resolve(strict=True)
if out.exists():p.error('fresh output directory required')
if subprocess.check_output(['git','status','--porcelain'],cwd=wine):p.error('commit candidate source before recording build evidence')
if not (wine/'dlls/win32u/aros/guest/pthread.h').exists():p.error('candidate lacks the guest profile')
out.mkdir();clang=a.llvm_bin/'clang';readobj=a.llvm_bin/'llvm-readobj';nm=a.llvm_bin/'llvm-nm'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
r={'result':'FAIL','scope':__doc__,'wine_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=wine,text=True).strip(),'commands':[],'objects':{},'inputs':{str(f.resolve()):sha(f) for f in [Path(__file__),clang,readobj,nm]}}
try:
 for name in ['class','window','message','painting','dc','gdiobj','font','defwnd','dibdrv/dc']:
  stem=name.replace('/','-');obj=out/(stem+'.o');dep=out/(stem+'.d')
  cmd=[str(clang),'--target=aarch64-windows','-c','-O2','-fms-extensions','-fasync-exceptions',
       '-D__WINESRC__','-D_WIN32U_','-D__WINE_PE_BUILD','-DWINE_AROS_GUEST','-include','stdarg.h',
       '-I'+str(wine/'dlls/win32u/aros/guest'),'-I'+str(generated),'-I'+str(wine/'include'),
       '-I'+str(wine/'include/msvcrt'),'-I'+str(wine/'dlls/win32u'),'-MD','-MF',str(dep),
       str(wine/'dlls/win32u'/(name+'.c')),'-o',str(obj)]
  run=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
  (out/(stem+'.log')).write_text(run.stdout+run.stderr);r['commands'].append({'argv':cmd,'exit':run.returncode})
  if run.returncode:raise RuntimeError(name+' object compilation failed')
  headers=dep.read_text().replace('\\\n','').split(': ',1)[1].split()
  for f in headers:r['inputs'][str(Path(f).resolve())]=sha(Path(f))
  inspect=subprocess.check_output([str(readobj),'--file-headers','--sections',str(obj)],text=True)
  (out/(stem+'-sections.txt')).write_text(inspect)
  if 'IMAGE_FILE_MACHINE_ARM64' not in inspect:raise RuntimeError('wrong object architecture')
  undefined=subprocess.check_output([str(nm),'--undefined-only',str(obj)],text=True)
  (out/(stem+'-undefined.txt')).write_text(undefined)
  if name in ['font','defwnd','dibdrv/dc'] and ('Name: .xdata' not in inspect or '__C_specific_handler' not in undefined):
   raise RuntimeError(name+' lacks compiled Windows SEH metadata/handler dependency')
  r['objects'][name]={'sha256':sha(obj),'warnings':run.stderr.count('warning:'),'undefined_symbols':undefined.splitlines()}
 for f,h in r['inputs'].items():
  if sha(Path(f))!=h:raise RuntimeError('input changed: '+f)
 r['result']='PE_OBJECTS_BUILT_NOT_LINKED_OR_EXECUTED'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'],r.get('error',''))
raise SystemExit(r['result']=='FAIL')
