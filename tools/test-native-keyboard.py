#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Check physical Native key mapping on HOST; not Wine/AROS keyboard execution."""
import argparse,hashlib,json,subprocess,re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--wine',type=Path,required=True);p.add_argument('--aros-header',type=Path,required=True)
p.add_argument('--out',type=Path,required=True);p.add_argument('--windows-clang',type=Path,required=True)
a=p.parse_args();wine=a.wine.resolve();header=a.aros_header.resolve();out=a.out.resolve()
if out.exists():p.error('fresh output required')
if subprocess.check_output(['git','status','--porcelain'],cwd=wine):p.error('clean candidate required')
input_header=header.with_name('inputevent.h')
for name,value in [('IECODE_LBUTTON',0x68),('IECODE_RBUTTON',0x69),('IECODE_MBUTTON',0x6a),('IECODE_UP_PREFIX',0x80)]:
 match=re.search(r'^#define\s+'+name+r'\s+(0x[0-9a-fA-F]+)\b',input_header.read_text(errors='replace'),re.M)
 if not match or int(match[1],16)!=value:p.error('changed Native button code: '+name)
out.mkdir(parents=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
source=out/'physical-keys.c'
source.write_text('''#include <assert.h>
#include <stdio.h>
#include "input.h"
#include "rawkeycodes.h"
int main(void)
{
 unsigned scan,flags,count=0;
 for(unsigned i=0;i<3;++i) {
  unsigned down[]={2,8,32},up[]={4,16,64};
  assert(aros_mouse_flags(4,0x68+i,&flags) && flags==(0x8001u|down[i]));
  assert(aros_mouse_flags(4,0xe8+i,&flags) && flags==(0x8001u|up[i]));
 }
 assert(aros_mouse_flags(3,0,&flags) && flags==0x8001);
 for(unsigned code=0;code<512;++code) {
  unsigned button=code&0x7f;flags=0xdead;
  if(code>255 || button<0x68 || button>0x6a)
   assert(!aros_mouse_flags(4,code,&flags) && flags==0xdead);
 }
 flags=0xdead;assert(!aros_mouse_flags(2,0,&flags) && flags==0xdead);

 assert(RAWKEY_A==0x20 && RAWKEY_RETURN==0x44 && RAWKEY_RSHIFT==0x61);
 assert(aros_raw_key(RAWKEY_A,&scan,&flags) && scan==0x1e && !flags);
 assert(aros_raw_key(RAWKEY_RETURN,&scan,&flags) && scan==0x1c && !flags);
 assert(aros_raw_key(RAWKEY_KP_ENTER,&scan,&flags) && scan==0xe01c && flags==1);
 assert(aros_raw_key(RAWKEY_RSHIFT,&scan,&flags) && scan==0x36 && flags==1);
 assert(aros_raw_key(RAWKEY_LSHIFT,&scan,&flags) && scan==0x2a && !flags);
 assert(aros_raw_key(RAWKEY_UP,&scan,&flags) && scan==0xe048 && flags==1);
 for(unsigned raw=0;raw<128;++raw) {
  unsigned down_scan=0,down_flags=0,up_scan=0,up_flags=0;
  int down=aros_raw_key(raw,&down_scan,&down_flags),up=aros_raw_key(raw|128,&up_scan,&up_flags);
  assert(down==up);
  if(!down)continue;
  ++count;assert(up_scan==down_scan && up_flags==(down_flags|2));
  assert(down_scan && (down_scan<=255 || (down_scan&0xff00)==0xe000));
  assert((down_flags&~1u)==0);
 }
 assert(count>90);
 for(unsigned raw=256;raw<65536;++raw) {
  scan=0xdead;flags=0xbeef;assert(!aros_raw_key(raw,&scan,&flags) && scan==0xdead && flags==0xbeef);
 }
 assert(!aros_raw_key(RAWKEY_PAUSE,&scan,&flags));
 assert(!aros_raw_key(RAWKEY_NM_WHEEL_UP,&scan,&flags));
 puts("PASS physical keys: A/Enter/keypad/Shift/arrow distinctions, paired make/break, bounded scan namespace and unsupported input refusal");
 return 0;
}
''')
r={'result':'FAIL','scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=wine,text=True).strip(),'inputs':{str(f):sha(f) for f in [wine/'dlls/win32u/aros/input.h',header,input_header,source,Path(__file__).resolve(),a.windows_clang.resolve()]},'commands':[]}
try:
 common=['-I'+str(wine/'dlls/win32u/aros'),'-I'+str(header.parent)]
 commands=[['clang','-std=c11','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',*common,str(source),'-o',str(out/'test')],[str(out/'test')],[str(a.windows_clang.resolve()),'--target=aarch64-windows-gnu','-fsyntax-only','-Werror','-I'+str(wine/'include/msvcrt'),'-I'+str(wine/'include'),*common,str(source)]]
 for i,cmd in enumerate(commands):
  x=subprocess.run(cmd,capture_output=True,text=True,timeout=60);(out/f'step-{i}.log').write_text(x.stdout+x.stderr);r['commands'].append({'argv':cmd,'exit':x.returncode})
  if x.returncode:raise RuntimeError('step '+str(i)+' failed')
 r['result']='HOST_PASS_WINDOWS_SYNTAX_NOT_AROS_EXECUTION'
except Exception as e:r['error']=str(e)
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result']);raise SystemExit(r['result']=='FAIL')
