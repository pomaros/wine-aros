#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Build the guest winevulkan.dll, loader and Unix side in one module, and Wine's
vulkan-1.dll forwarder. No runtime verdict."""
import argparse,hashlib,json,os,re,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True,help='clean source tree')
p.add_argument('--wine-tools',type=Path,required=True,help='configured Wine build with winegcc and PE import libraries')
p.add_argument('--generated-include',type=Path,required=True)
p.add_argument('--win32u-def',type=Path,required=True,help='win32u.def of the guest Win32u this module runs with')
p.add_argument('--target',default='aarch64-windows',help='aarch64-windows, or arm64ec-windows for an ARM64X module')
p.add_argument('--native-objects',type=Path,help='with arm64ec-windows: the aarch64-windows output of this tool for the same source')
p.add_argument('--llvm-bin',type=Path,default=Path('/opt/homebrew/opt/llvm/bin'))
p.add_argument('--llvm-mingw-bin',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args();wine=a.wine.resolve();tools=a.wine_tools.resolve();gen=a.generated_include.resolve(strict=True);out=a.out.resolve()
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=wine):p.error('clean source required')
ec=a.target=='arm64ec-windows'
if ec and not a.native_objects:p.error('arm64ec-windows needs --native-objects')
out.mkdir(parents=True);clang=a.llvm_bin/'clang';src=wine/'dlls/winevulkan';mingw=a.llvm_mingw_bin.resolve()
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
r={'result':'FAIL','scope':__doc__,'target':a.target,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=wine,text=True).strip(),'commands':[],'inputs':{str(Path(__file__).resolve()):sha(__file__),str(a.win32u_def.resolve()):sha(a.win32u_def)}}
env={**os.environ,'PATH':str(mingw)+':'+str(a.llvm_bin)+':'+os.environ['PATH']}
def run(cmd,log,cwd=None,timeout=900):
 call=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,timeout=timeout,cwd=cwd,env=env);(out/log).write_text(call.stdout+call.stderr)
 r['commands'].append({'argv':list(map(str,cmd)),'exit':call.returncode})
 if call.returncode:raise RuntimeError(log+' failed')
 return call
common=['-c','-O2','-ffunction-sections','-fdata-sections','-fms-extensions','-fasync-exceptions','-D__WINESRC__','-include','stdarg.h','-I'+str(gen),'-I'+str(wine/'include'),'-I'+str(wine/'include/msvcrt'),'-I'+str(src)]
sides={'loader.c':['-DWINE_AROS_WINEVULKAN'],'loader_thunks.c':['-DWINE_AROS_WINEVULKAN'],
       'vulkan.c':['-D__WINE_PE_BUILD','-DWINE_AROS_GUEST','-I'+str(wine/'dlls/win32u/aros/guest')],'vulkan_thunks.c':['-D__WINE_PE_BUILD','-DWINE_AROS_GUEST','-I'+str(wine/'dlls/win32u/aros/guest')]}
def compile_all(target,suffix):
 objs=[]
 for name,flags in sides.items():
  obj=out/(name[:-2]+suffix+'.o');r['inputs'][str(src/name)]=sha(src/name)
  run([clang,'--target='+target,*common,*flags,src/name,'-o',obj],name[:-2]+suffix+'.log');objs.append(obj)
 for name in ['guest_callback_arm64.S']:
  source=wine/'dlls/ntdll/aros'/name;obj=out/(source.stem+suffix+'.o');r['inputs'][str(source)]=sha(source)
  run([clang,'--target='+target,'-c','-DWINE_AROS_GUEST','-D__WINE_PE_BUILD','-I'+str(gen),'-I'+str(wine/'include'),'-I'+str(wine/'include/msvcrt'),source,'-o',obj],source.stem+suffix+'.log');objs.append(obj)
 return objs
try:
 objs=compile_all(a.target,'')
 native=[]
 if ec:
  nat=a.native_objects.resolve();nm=json.loads((nat/'result.json').read_text())
  if nm['source_commit']!=r['source_commit'] or nm['target']!='aarch64-windows':raise RuntimeError('native objects of another source')
  native=[Path(x) for x in nm['objects']]
 implib=out/'libwin32u.a'
 machine='arm64ec' if ec else 'arm64'
 run([mingw/'llvm-dlltool','-m',machine,*(['-N',a.win32u_def.resolve()] if ec else []),'-d',a.win32u_def.resolve(),'-D','win32u.dll','-l',implib],'implib.log')
 libs=[tools/'dlls'/name/'aarch64-windows'/('lib'+name+'.a') for name in ['advapi32','ucrtbase','kernel32','ntdll']]
 cmd=[tools/'tools/winegcc/winegcc','-o',out/'winevulkan.dll','--wine-objdir',tools,'-b',a.target,*(['-marm64x'] if ec else []),'-shared',src/'winevulkan.spec','-Wb,--prefer-native',*native,*objs,implib,tools/'dlls/winecrt0/aarch64-windows/libwinecrt0.a',tools/'libs/compiler-rt/aarch64-windows/libcompiler-rt.a',*libs]
 run(cmd,'link.log',cwd=tools)
 report=run([a.llvm_bin/'llvm-readobj','--file-headers','--coff-imports','--coff-exports',out/'winevulkan.dll'],'inspection.log').stdout
 r['imports']=sorted(set(re.findall(r'Import \{\s+Name: (\S+)',report)));r['exports']=len(re.findall(r'Export \{',report))
 if not set(r['imports'])<={'ntdll.dll','ucrtbase.dll','kernel32.dll','kernelbase.dll','win32u.dll','advapi32.dll'}:raise RuntimeError('unexpected import provider '+str(r['imports']))
 r['objects']=[str(o) for o in objs];r['dll_sha256']=sha(out/'winevulkan.dll');r['result']='PE_DLL_LINKED_NOT_EXECUTED'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print({'result':r['result'],'exports':r.get('exports'),'imports':r.get('imports'),'error':r.get('error')})
raise SystemExit(r['result']=='FAIL')
