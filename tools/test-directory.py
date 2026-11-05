#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Check copied directory/metadata transport on HOST; no AROS runtime verdict."""
import argparse, hashlib, json, subprocess
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--source', type=Path, required=True, help='clean Wine source candidate')
p.add_argument('--out', type=Path, required=True, help='fresh evidence directory')
p.add_argument('--clang', type=Path, default=Path('/opt/homebrew/opt/llvm/bin/clang'))
a = p.parse_args()
source = a.source.resolve(strict=True)
out = a.out.resolve()
if out.exists():
    p.error('fresh output required')
if subprocess.check_output(['git', 'status', '--porcelain'], cwd=source):
    p.error('clean source required')
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source, text=True).strip()
root = source / 'dlls/ntdll/aros'
out.mkdir(parents=True)
receipt = {'result': 'FAIL', 'scope': __doc__, 'source_commit': head, 'commands': []}
inputs = [Path(__file__).resolve(), root/'file.c', root/'file.h', root/'object.c', root/'object.h',
          root/'tests/file.c', root/'tests/directory.c', root/'tests/directory-create.c', root/'dispatch_arm64.S']
hash_file = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
frozen = {str(f): hash_file(f) for f in inputs}
try:
    receipt['compiler_version'] = subprocess.check_output([str(a.clang), '--version'], text=True).splitlines()[0]
    commands = []
    for name in ('file', 'directory', 'directory-create'):
        commands.append([str(a.clang), '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', '-g',
                         '-MD', '-MF', str(out/(name+'.d')), str(root/('tests/'+name+'.c')),
                         str(root/'file.c'), str(root/'object.c'), '-o', str(out/name)])
        commands.append([str(out/name)])
    commands.append([str(a.clang), '--target=aarch64-w64-windows-gnu', '-c',
                     str(root/'dispatch_arm64.S'), '-o', str(out/'dispatch.o')])
    for i, command in enumerate(commands):
        result = subprocess.run(command, capture_output=True, text=True, timeout=60)
        log = out/f'step-{i}.log'
        log.write_text(result.stdout+result.stderr)
        receipt['commands'].append({'argv': command, 'exit': result.returncode, 'log_sha256': hash_file(log)})
        if result.returncode:
            raise RuntimeError(f'step{i} failed')
    for name in ('file', 'directory', 'directory-create'):
        for dep in (out/(name+'.d')).read_text().replace('\\\n', '').split(': ', 1)[1].split():
            f = Path(dep).resolve(strict=True)
            frozen[str(f)] = hash_file(f)
    if frozen != {name: hash_file(Path(name)) for name in frozen}:
        raise RuntimeError('input changed during check')
    if head != subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source, text=True).strip() or subprocess.check_output(['git', 'status', '--porcelain'], cwd=source):
        raise RuntimeError('source changed during check')
    receipt.update(result='HOST_DIRECTORY_METADATA_PASS_NOT_EXECUTED', input_hashes=frozen,
                   binary_hashes={name: hash_file(out/name) for name in ('file', 'directory', 'directory-create', 'dispatch.o')})
except Exception as error:
    receipt['error'] = str(error)
(out/'result.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(receipt['result'], receipt.get('error', ''))
raise SystemExit(receipt['result']=='FAIL')
