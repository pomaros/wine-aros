#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Execute the actual guest directory-SD validator on an AArch64 Darwin host."""
import argparse,hashlib,json,platform,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wine',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
if sys.platform!='darwin' or platform.machine()!='arm64':p.error('this execution check requires an AArch64 Darwin host')
source=a.wine.resolve();out=a.out.resolve()
if subprocess.check_output(['git','status','--porcelain'],cwd=source):p.error('commit the Wine source before recording evidence')
if out.exists():p.error('fresh output required')
asm=source/'dlls/ntdll/aros/dispatch_arm64.S';test=source/'dlls/ntdll/aros/tests/directory-security.c';text=asm.read_text();marker='__wine_aros_default_directory_sd:\n';assert text.count(marker)==1
body=text[text.index(marker):].replace('__wine_aros_default_directory_sd','_wcon_sd');assert not any(x in body for x in ['.section',' x18',' w18',' bl '])
out.mkdir(parents=True);generated=out/'validator.S';generated.write_text('.text\n.balign 4\n.global _wcon_sd\n'+body)
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();record={'scope':__doc__,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip(),'inputs':{str(f):sha(f) for f in [asm,test,Path(__file__).resolve()]},'result':'FAIL','commands':[]}
try:
 for i,cmd in enumerate([['clang','-O1','-g','-fsanitize=address,undefined',str(test),str(generated),'-o',str(out/'test')],[str(out/'test')]]):
  run=subprocess.run(cmd,capture_output=True,text=True,timeout=30);(out/f'{i}.log').write_text(run.stdout+run.stderr);record['commands'].append({'argv':cmd,'exit':run.returncode})
  if run.returncode or run.stderr:raise RuntimeError(f'step{i} failed or emitted diagnostics')
  if i==1 and 'PASS directory security:' not in run.stdout:raise RuntimeError('missing execution marker')
 record['result']='HOST_GUEST_ASSEMBLY_PASS_NOT_AROS_EXECUTED'
except Exception as e:record['error']=str(e)
(out/'result.json').write_text(json.dumps(record,indent=2)+'\n');print(record['result']);raise SystemExit(record['result']=='FAIL')
