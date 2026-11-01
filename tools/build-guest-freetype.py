#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Build pinned FreeType as Windows ARM64 static code; no link/runtime claim."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--freetype',type=Path,required=True);p.add_argument('--wine',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--llvm-bin',type=Path,default=Path('/opt/homebrew/opt/llvm/bin'))
a=p.parse_args();src=a.freetype.resolve();wine=a.wine.resolve();out=a.out.resolve();llvm=a.llvm_bin.resolve()
def git(folder,*args):return subprocess.check_output(['git',*args],cwd=folder,text=True).strip()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
if out.exists():p.error('fresh output required')
if git(src,'rev-parse','HEAD')!='0a0221a1347e2f1e07c395263540026e9a0aa7c7':p.error('pinned FreeType2.14.3 required')
if git(src,'status','--porcelain') or git(wine,'status','--porcelain'):p.error('clean source checkouts required')
out.mkdir(parents=True);build=out/'build'
r={'result':'FAIL','scope':__doc__,'freetype_commit':git(src,'rev-parse','HEAD'),'wine_commit':git(wine,'rev-parse','HEAD'),'commands':[],'inputs':{}}
def run(cmd,name):
 call=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,timeout=120)
 (out/name).write_text(call.stdout+call.stderr);r['commands'].append({'argv':list(map(str,cmd)),'exit':call.returncode})
 if call.returncode:raise RuntimeError(name+' failed')
 return call.stdout
try:
 flags='-D__WINE_PE_BUILD -I'+str(wine/'include')+' -I'+str(wine/'include/msvcrt')
 rcflags='-I '+str(wine/'include')+' -I '+str(wine/'include/msvcrt')
 run(['cmake','-S',src,'-B',build,'-G','Ninja','-DCMAKE_SYSTEM_NAME=Windows','-DCMAKE_SYSTEM_PROCESSOR=ARM64',
      '-DCMAKE_C_COMPILER='+str(llvm/'clang'),'-DCMAKE_C_COMPILER_TARGET=aarch64-windows',
      '-DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY','-DCMAKE_AR='+str(llvm/'llvm-ar'),
      '-DCMAKE_RC_COMPILER='+str(llvm/'llvm-rc'),'-DCMAKE_C_FLAGS='+flags,'-DCMAKE_RC_FLAGS='+rcflags,
      '-DBUILD_SHARED_LIBS=OFF','-DCMAKE_BUILD_TYPE=Release',
      *['-DFT_DISABLE_'+x+'=TRUE' for x in ['ZLIB','BZIP2','PNG','HARFBUZZ','BROTLI']]],'configure.log')
 run(['cmake','--build',build,'--parallel','2'],'build.log')
 objects=list((build/'CMakeFiles/freetype.dir').rglob('*.obj'))
 if not objects:raise RuntimeError('no C objects')
 headers=run([llvm/'llvm-readobj','--file-headers',*objects],'object-headers.txt')
 if headers.count('Format: COFF-ARM64')!=len(objects):raise RuntimeError('non-ARM64 object')
 deps=run(['ninja','-C',build,'-t','deps'],'dependencies.txt')
 files={Path(__file__).resolve(),src/'LICENSE.TXT',src/'docs/FTL.TXT',build/'CMakeCache.txt',build/'build.ninja',llvm/'clang',llvm/'llvm-ar',llvm/'llvm-rc'}
 for line in deps.splitlines():
  if line.startswith('    '):
   f=Path(line.strip());f=f if f.is_absolute() else build/f
   if f.is_file():files.add(f.resolve())
 r['inputs']={str(f):sha(f) for f in sorted(files)}
 r['objects']={str(f):sha(f) for f in objects};r['coff_arm64_objects']=len(objects)
 r['library']=str(build/'freetype.lib');r['library_sha256']=sha(build/'freetype.lib')
 r['license']='FTL; preserve upstream notices and FreeType Team attribution'
 if git(src,'status','--porcelain') or git(wine,'status','--porcelain'):raise RuntimeError('source changed')
 r['result']='ARM64_WINDOWS_STATIC_LIBRARY_BUILT_NOT_LINKED_OR_EXECUTED'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['result','error'] if k in r}))
raise SystemExit(r['result']=='FAIL')
