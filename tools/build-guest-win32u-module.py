#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Compile the direct PE Win32u implementation profile; no DLL/runtime verdict."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--generated-include',type=Path,required=True)
p.add_argument('--widl',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
p.add_argument('--freetype-source',type=Path);p.add_argument('--freetype-build',type=Path)
p.add_argument('--llvm-bin',type=Path,default=Path('/opt/homebrew/opt/llvm/bin'))
p.add_argument('--target',default='aarch64-windows',help='clang target: aarch64-windows (ARM64) or arm64ec-windows (ARM64EC, for x64 processes)')
a=p.parse_args();wine=a.wine.resolve();out=a.out.resolve();generated=a.generated_include.resolve(strict=True)
if bool(a.freetype_source)!=bool(a.freetype_build):p.error('both FreeType source and build are required')
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=wine):p.error('commit candidate source first')
if not (wine/'dlls/win32u/aros/guest_module.c').is_file():p.error('guest implementation entry required')
out.mkdir(parents=True);headers=out/'generated';headers.mkdir();clang=a.llvm_bin/'clang'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def git(x):return subprocess.check_output(['git','rev-parse',x],cwd=wine,text=True).strip()
r={'result':'FAIL','scope':__doc__,'target':a.target,'source_commit':git('HEAD'),'source_tree':git('HEAD^{tree}'),'commands':[],'objects':[],
   'inputs':{str(f.resolve()):sha(f) for f in [Path(__file__),clang,a.widl,wine/'dlls/win32u/Makefile.in']}}
ft_flags=[]
r['static_libraries']={}
if a.freetype_source:
 ft=a.freetype_source.resolve(strict=True);fb=a.freetype_build.resolve(strict=True);lib=fb/'freetype.lib'
 if not lib.is_file():p.error('FreeType static library required')
 if subprocess.check_output(['git','status','--porcelain'],cwd=ft):p.error('clean FreeType source required')
 r['freetype_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ft,text=True).strip()
 r['static_libraries'][str(lib)]=sha(lib);r['inputs'][str(lib)]=sha(lib)
 for folder in [ft/'include',fb/'include']:
  for header in folder.rglob('*'):
   if header.is_file():r['inputs'][str(header)]=sha(header)
 for notice in [ft/'LICENSE.TXT',ft/'docs/FTL.TXT']:r['inputs'][str(notice)]=sha(notice)
 ft_flags=['-DSONAME_LIBFREETYPE="static"','-DHAVE_FT2BUILD_H','-I'+str(fb/'include'),'-I'+str(ft/'include')]
# IDL generation may resolve transitive Wine or previously generated headers.
for folder in [wine/'include',generated]:
 for f in folder.rglob('*'):
  if f.is_file():r['inputs'][str(f.resolve())]=sha(f)
def run(cmd,log):
 call=subprocess.run(cmd,capture_output=True,text=True,timeout=60);(out/log).write_text(call.stdout+call.stderr)
 r['commands'].append({'argv':cmd,'exit':call.returncode});return call
try:
 for name in ['d3d11','d3d12','d3d11sdklayers','d3d12sdklayers']:
  cmd=[str(a.widl.resolve()),'-h','-o',str(headers/(name+'.h')),'--nostdinc','-I'+str(headers),'-I'+str(wine/'include'),'-I'+str(generated),'-D__WINESRC__',str(wine/'include'/(name+'.idl'))]
  if run(cmd,name+'-widl.log').returncode:raise RuntimeError(name+' header generation failed')
 names=re.findall(r'([\w/]+\.c)',(wine/'dlls/win32u/Makefile.in').read_text())
 names=[x for x in names if x not in ['main.c','syscall.c']]+['aros/guest_module.c']
 for name in names:
  stem=name[:-2].replace('/','-');obj=out/(stem+'.o');dep=out/(stem+'.d')
  cmd=[str(clang),'--target='+a.target,'-c','-O2','-ffunction-sections','-fdata-sections','-fms-extensions','-fasync-exceptions',
       '-D__WINESRC__','-D_WIN32U_','-D__WINE_PE_BUILD','-DWINE_AROS_GUEST','-include','stdarg.h',
       '-I'+str(wine/'dlls/win32u/aros/guest'),'-I'+str(headers),'-I'+str(generated),'-I'+str(wine/'include'),
       '-I'+str(wine/'include/msvcrt'),'-I'+str(wine/'dlls/win32u'),'-MD','-MF',str(dep),str(wine/'dlls/win32u'/name),'-o',str(obj)]
  if name=='freetype.c':cmd[1:1]=ft_flags
  call=run(cmd,stem+'.log');entry={'name':name,'exit':call.returncode}
  if not call.returncode:
   entry['sha256']=sha(obj)
   for header in dep.read_text().replace('\\\n','').split(': ',1)[1].split():
    f=Path(header);r['inputs'][str(f.resolve())]=sha(f)
  r['objects'].append(entry)
 r['failed']=[x['name'] for x in r['objects'] if x['exit']]
 for f,h in r['inputs'].items():
  if sha(Path(f))!=h:raise RuntimeError('input changed: '+f)
 if git('HEAD')!=r['source_commit'] or subprocess.check_output(['git','status','--porcelain'],cwd=wine):raise RuntimeError('source changed')
 r['generated_headers']={f.name:sha(f) for f in headers.glob('*.h')}
 r['result']='PARTIAL_OBJECT_BUILD_NOT_LINKED' if r['failed'] else 'PE_OBJECTS_BUILT_NOT_LINKED_OR_EXECUTED'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print({'result':r['result'],'failed':r.get('failed'),'error':r.get('error')})
raise SystemExit(r['result']=='FAIL')
