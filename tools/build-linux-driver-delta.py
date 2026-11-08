#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Build the selected AROS driver object against a frozen deployed cohort."""
import argparse, json, runpy, shlex, subprocess
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('wine-source','wine-build','reference','cc','out'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();source=a.wine_source.resolve();build=a.wine_build.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 helper=runpy.run_path(str(Path(__file__).with_name('build-linux-ntsync-delta.py')));recipe=helper['recipe'];sha=helper['sha'];variables={'CC':str(a.cc.resolve()),'CFLAGS':'-g -O2','LDFLAGS':''};commands=[]
 def run(command):
  commands.append(command)
  with (out/'build.log').open('a') as log:subprocess.run(command,cwd=build,stdout=log,stderr=subprocess.STDOUT,check=True)
  (out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
 link=recipe(build/'Makefile','dlls/win32u/win32u.so',variables,out/'reference-win32u.so');run(link)
 if sha(out/'reference-win32u.so')!=sha(a.reference):raise ValueError('reference re-link differs from deployed win32u')
 frozen=out/'driver.c';frozen.write_bytes((source/'dlls/win32u/driver.c').read_bytes())
 compile=recipe(build/'Makefile','dlls/win32u/driver.o',variables,out/'driver.o');compile=[str(frozen) if token.endswith('/dlls/win32u/driver.c') else token for token in compile];compile+=['-MD','-MF',str(out/'driver.d')];run(compile)
 candidate=[str(out/'driver.o') if token=='dlls/win32u/driver.o' else token for token in link];candidate[candidate.index('-o')+1]=str(out/'win32u.so');run(candidate)
 inputs={}
 for command in commands:
  for token in command:
   file=Path(token);file=file if file.is_absolute() else build/file
   if file.is_file() and file.suffix in ('.o','.c','.so'):inputs[str(file)]=sha(file)
 for dep in out.glob('*.d'):
  for token in shlex.split(dep.read_text().replace('\\\n',' ').split(':',1)[1]):
   file=Path(token);file=file if file.is_absolute() else build/file
   if file.is_file():inputs[str(file)]=sha(file)
 receipt={'verdict':'COMPILED_NOT_EXECUTED','scope':'Only the selected driver.o replaces the deployed win32u cohort','source_commit':subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip(),'source_status':subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True),'reference_relink_equal':True,'reference_sha256':sha(a.reference),'candidate_sha256':sha(out/'win32u.so'),'inputs':inputs}
 (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='inputs'}))
if __name__=='__main__':main()
