#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Link and inspect the real ARM64 guest Win32u DLL; execution is a separate gate."""
import argparse,hashlib,json,re,struct,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--objects',type=Path,required=True)
p.add_argument('--wine-tools',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
p.add_argument('--llvm-bin',type=Path,default=Path('/opt/homebrew/opt/llvm/bin'))
p.add_argument('--linker',type=Path,default=Path('/opt/homebrew/bin/lld-link'))
p.add_argument('--target',default='aarch64-windows',help='clang target of the objects: aarch64-windows or arm64ec-windows')
p.add_argument('--native-objects',type=Path,help='with arm64ec-windows: the aarch64-windows objects of the same source; the result is an ARM64X DLL linked through winegcc, as Wine links its own')
p.add_argument('--llvm-mingw-bin',type=Path,help='with arm64ec-windows: LLVM-MinGW bin directory for winegcc')
a=p.parse_args();wine=a.wine.resolve();objects=a.objects.resolve();tools=a.wine_tools.resolve();out=a.out.resolve()
if out.exists():p.error('fresh output required')
manifest=json.loads((objects/'result.json').read_text())
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=wine,text=True).strip()
if subprocess.check_output(['git','status','--porcelain'],cwd=wine):p.error('clean source required')
if manifest['result']!='PE_OBJECTS_BUILT_NOT_LINKED_OR_EXECUTED' or manifest['source_commit']!=commit:p.error('complete objects matching source required')
if manifest.get('target','aarch64-windows')!=a.target:p.error('objects were compiled for '+manifest.get('target','aarch64-windows'))
ec=a.target=='arm64ec-windows';machine='arm64ec' if ec else 'arm64';machine_tag='IMAGE_FILE_MACHINE_ARM64EC' if ec else 'IMAGE_FILE_MACHINE_ARM64'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for f,h in manifest['inputs'].items():
 if sha(Path(f))!=h:p.error('changed compile input: '+f)
objs=[objects/(x['name'][:-2].replace('/','-')+'.o') for x in manifest['objects']]
for obj,record in zip(objs,manifest['objects']):
 if sha(obj)!=record['sha256']:p.error('changed object: '+str(obj))
out.mkdir(parents=True);clang=a.llvm_bin/'clang';readobj=a.llvm_bin/'llvm-readobj';winebuild=tools/'tools/winebuild/winebuild'
r={'result':'FAIL','scope':__doc__,'target':a.target,'source_commit':commit,'commands':[],'inputs':{str(f.resolve()):sha(f) for f in [Path(__file__),objects/'result.json',clang,readobj,winebuild,a.linker]},'compile_manifest_sha256':sha(objects/'result.json')}
def run(cmd,log):
 call=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,timeout=60);(out/log).write_text(call.stdout+call.stderr)
 r['commands'].append({'argv':list(map(str,cmd)),'exit':call.returncode})
 if call.returncode:raise RuntimeError(log+' failed')
 return call
try:
 transport=[]
 for name in ['server_wire.c','server_client.c','server_guest.c','guest_callback_arm64.S','server_packet_arm64.S']:
  source=wine/'dlls/ntdll/aros'/name;obj=out/(source.stem+'-transport.o');r['inputs'][str(source)]=sha(source)
  run([clang,'--target='+a.target,'-DWINE_AROS_GUEST','-D__WINE_PE_BUILD','-I'+str(wine/'include'),'-I'+str(wine/'include/msvcrt'),'-O2','-ffunction-sections','-fdata-sections','-c',source,'-o',obj],source.stem+'.log');transport.append(obj)
 spec=wine/'dlls/win32u/win32u.spec';r['inputs'][str(spec)]=sha(spec)
 run([winebuild,'--def','--target='+a.target,'-E',spec,'-o',out/'win32u.def'],'exports.log')
 libs=[tools/'dlls'/name/'aarch64-windows'/('lib'+name+'.a') for name in ['ntdll','ucrtbase','kernel32']]
 libs += [Path(f) for f in manifest.get('static_libraries',{})]
 for f in libs:r['inputs'][str(f)]=sha(f)
 if ec:
  if not a.native_objects or not a.llvm_mingw_bin:raise RuntimeError('arm64ec-windows needs --native-objects and --llvm-mingw-bin')
  native=a.native_objects.resolve();nm=json.loads((native/'result.json').read_text())
  if nm['result']!='PE_OBJECTS_BUILT_NOT_LINKED_OR_EXECUTED' or nm['source_commit']!=commit or nm.get('target','aarch64-windows')!='aarch64-windows':raise RuntimeError('native objects must be a complete aarch64-windows build of the same source')
  r['inputs'][str(native/'result.json')]=sha(native/'result.json');nobjs=[native/(x['name'][:-2].replace('/','-')+'.o') for x in nm['objects']]
  for obj,record in zip(nobjs,nm['objects']):
   if sha(obj)!=record['sha256']:raise RuntimeError('changed native object: '+str(obj))
  ntransport=[]
  for name in ['server_wire.c','server_client.c','server_guest.c','guest_callback_arm64.S','server_packet_arm64.S']:
   source=wine/'dlls/ntdll/aros'/name;obj=out/(source.stem+'-native-transport.o')
   run([clang,'--target=aarch64-windows','-DWINE_AROS_GUEST','-D__WINE_PE_BUILD','-I'+str(wine/'include'),'-I'+str(wine/'include/msvcrt'),'-O2','-ffunction-sections','-fdata-sections','-c',source,'-o',obj],source.stem+'-native.log');ntransport.append(obj)
  winegcc=tools/'tools/winegcc/winegcc';crt=[tools/'dlls/winecrt0/aarch64-windows/libwinecrt0.a',tools/'libs/compiler-rt/aarch64-windows/libcompiler-rt.a']
  for f in [winegcc,*crt]:r['inputs'][str(f)]=sha(f)
  import os;env={**os.environ,'PATH':str(a.llvm_mingw_bin.resolve())+':'+str(a.llvm_bin.resolve())+':'+os.environ['PATH']}
  cmd=[winegcc,'-o',out/'win32u.dll','--wine-objdir',tools,'-b','arm64ec-windows','-marm64x','-shared',spec,'-Wb,--prefer-native',*nobjs,*sorted(ntransport),*objs,*sorted(transport),*crt,*libs]
  call=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,timeout=600,cwd=tools,env=env);(out/'link.log').write_text(call.stdout+call.stderr)
  r['commands'].append({'argv':list(map(str,cmd)),'exit':call.returncode})
  if call.returncode:raise RuntimeError('link.log failed')
  link=call;machine_tag='IMAGE_FILE_MACHINE_ARM64X'
 else:
  link=run([a.linker,'/dll','/entry:DllMain','/nodefaultlib','/machine:'+machine,'/dynamicbase','/nxcompat','/timestamp:0','/opt:ref','/def:'+str(out/'win32u.def'),'/out:'+str(out/'win32u.dll'),*objs,*sorted(transport),*libs],'link.log')
 r['link_warnings']=link.stderr.count('warning:')
 report=run([readobj,'--file-headers','--coff-imports','--coff-exports',out/'win32u.dll'],'inspection.log').stdout
 if machine_tag not in report or 'IMAGE_FILE_DLL' not in report:raise RuntimeError('wrong output format')
 expected={name:int(ordinal) for name,ordinal in re.findall(r'^\s+(\w+) @(\d+)',(out/'win32u.def').read_text(),re.M)}
 actual={name:int(ordinal) for ordinal,name in re.findall(r'Export \{\s+Ordinal: (\d+)\s+Name: (\w+)',report)}
 if any(actual.get(name)!=ordinal for name,ordinal in expected.items()):raise RuntimeError('export names/ordinals differ from Wine spec')
 extra=set(actual)-set(expected)
 if extra!={'CopyImage','DrawTextW','GetStockObject','LoadImageW'}:raise RuntimeError('unexpected helper exports '+str(sorted(extra)))
 r['implicit_helper_exports']={name:actual[name] for name in sorted(extra)}
 r['exports']=len(actual);r['imports']={}
 for block in re.findall(r'Import \{(.*?)\n\}',report,re.S):
  name=re.search(r'Name: (\S+)',block).group(1);symbols=re.findall(r'Symbol: (\S+) \(',block)
  if name in r['imports']:continue # an ARM64X image's alternate view repeats its providers
  if name not in ['ntdll.dll','ucrtbase.dll','kernel32.dll']:raise RuntimeError('unexpected import provider '+name)
  dll=tools/'dlls'/name[:-4]/'aarch64-windows'/name;r['inputs'][str(dll)]=sha(dll)
  available=run([readobj,'--coff-exports',dll],name+'-exports.log').stdout
  exports=set(re.findall(r'Name: (\S+)',available));missing=set(symbols)-exports
  if missing:raise RuntimeError('missing exports in '+name+': '+str(sorted(missing)))
  r['imports'][name]=symbols
 blob=(out/'win32u.dll').read_bytes();pe=struct.unpack_from('<I',blob,60)[0];sections,optional=struct.unpack_from('<H',blob,pe+6)[0],struct.unpack_from('<H',blob,pe+20)[0]
 for i in range(sections):
  flags=struct.unpack_from('<I',blob,pe+24+optional+40*i+36)[0]
  if flags&0x20000000 and flags&0x80000000:raise RuntimeError('executable writable section')
 for f,h in r['inputs'].items():
  if sha(Path(f))!=h:raise RuntimeError('input changed '+f)
 r['objects']={str(f):sha(f) for f in objs+transport};r['dll_sha256']=sha(out/'win32u.dll')
 r['result']='PE_DLL_LINKED_NOT_EXECUTED'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print({'result':r['result'],'exports':r.get('exports'),'error':r.get('error')})
raise SystemExit(r['result']=='FAIL')
