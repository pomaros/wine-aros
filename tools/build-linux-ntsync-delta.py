#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Enable pinned Wine's Linux NTSync code in an existing diagnostic cohort.

Re-link both frozen references byte-for-byte before replacing only sync.o and
inproc_sync.o. This is a component delta, not a coherent Wine distribution.
"""
import argparse, hashlib, json, re, shlex, subprocess
from pathlib import Path

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def recipe(makefile,target,variables,output):
 text=makefile.read_text().replace('\\\n',' ')
 match=re.search(r'^'+re.escape(target)+r':[^\n]*\n\t([^\n]+)',text,re.M)
 if not match:raise ValueError('missing build recipe: '+target)
 command=match.group(1).replace('$@',str(output))
 for key,value in variables.items():command=command.replace('$('+key+')',value)
 if '$(' in command:raise ValueError('unresolved recipe variable: '+command)
 return shlex.split(command)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('wine-source','wine-build','ntdll-link-command','reference-ntdll','reference-server','uapi','cc','out'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();source=a.wine_source.resolve();build=a.wine_build.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 commit=json.loads((Path(__file__).resolve().parents[1]/'upstream.lock.json').read_text())['source']['commit']
 header=a.uapi.resolve()/'linux/ntsync.h'
 if sha(header)!='006437ee52a3e04f921df77081eb5c21c44c71f598b10ac534c6ef9e78296262':raise ValueError('Linux v6.14 UAPI identity differs')
 variables={'CC':str(a.cc.resolve()),'CFLAGS':'-g -O2','LDFLAGS':''};commands=[]
 def run(command):
  commands.append(command)
  with (out/'build.log').open('a') as log:
   subprocess.run(command,cwd=build,stdout=log,stderr=subprocess.STDOUT,check=True)
  (out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
 link_nt=shlex.split(a.ntdll_link_command.read_text().splitlines()[-1]);link_server=recipe(build/'Makefile','server/wineserver',variables,out/'wineserver')
 def output(command,path):
  command=list(command);command[command.index('-o')+1]=str(path);return command
 ref_nt=out/'reference-ntdll.so';ref_server=out/'reference-wineserver'
 run(output(link_nt,ref_nt));run(output(link_server,ref_server))
 if sha(ref_nt)!=sha(a.reference_ntdll) or sha(ref_server)!=sha(a.reference_server):raise ValueError('reference re-link differs from deployed cohort')
 for relative,target,name in [('dlls/ntdll/unix/sync.c','dlls/ntdll/unix/sync.o','sync'),('server/inproc_sync.c','server/inproc_sync.o','inproc_sync')]:
  frozen=out/(name+'.c');frozen.write_bytes(subprocess.check_output(['git','-C',str(source),'show',commit+':'+relative]))
  if frozen.read_bytes()!=(source/relative).read_bytes():raise ValueError('selected source differs from pinned input: '+relative)
  command=recipe(build/'Makefile',target,variables,out/(name+'.o'))
  command=[str(frozen) if token==str(source/relative) else token for token in command]
  command+=['-I'+str((source/relative).parent),'-I'+str(a.uapi.resolve()),'-DHAVE_LINUX_NTSYNC_H=1','-MD','-MF',str(out/(name+'.d'))]
  run(command)
 candidate_nt=output(link_nt,out/'ntdll.so');candidate_nt=[str(out/'sync.o') if token=='dlls/ntdll/unix/sync.o' else token for token in candidate_nt]
 candidate_server=[str(out/'inproc_sync.o') if token=='server/inproc_sync.o' else token for token in link_server]
 run(candidate_nt);run(candidate_server)
 inputs={}
 for command in commands:
  for token in command:
   file=Path(token);file=file if file.is_absolute() else build/file
   if file.is_file() and file.suffix in ('.o','.c','.h'):inputs[str(file)]=sha(file)
 for dep in out.glob('*.d'):
  text=dep.read_text().replace('\\\n',' ').split(':',1)[1]
  for token in shlex.split(text):
   file=Path(token);file=file if file.is_absolute() else build/file
   if file.is_file():inputs[str(file)]=sha(file)
 receipt={'verdict':'COMPILED_NOT_EXECUTED','scope':'Pinned Linux NTSync feature enabled in ntdll Unix sync and wineserver only','wine_commit':commit,'uapi_sha256':sha(header),'reference_relink_equal':True,'reference':{'ntdll':sha(a.reference_ntdll),'wineserver':sha(a.reference_server)},'candidate':{'ntdll':sha(out/'ntdll.so'),'wineserver':sha(out/'wineserver')},'inputs':inputs}
 (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='inputs'}))
if __name__=='__main__':main()
