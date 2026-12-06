#!/usr/bin/env python3
"""Stage the native amd64 Node executable at the appliance's fixed launch path."""
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys


def interpreter(binary):
    data = Path(binary).read_bytes()
    if data[:6] != b'\x7fELF\x02\x01' or struct.unpack_from('<H', data, 18)[0] != 62:
        raise ValueError('runtime requires a Linux x86_64 ELF executable')
    offset = struct.unpack_from('<Q', data, 32)[0]
    size, count = struct.unpack_from('<HH', data, 54)
    for index in range(count):
        entry = offset + index * size
        if struct.unpack_from('<I', data, entry)[0] == 3:
            start = struct.unpack_from('<Q', data, entry + 8)[0]
            length = struct.unpack_from('<Q', data, entry + 32)[0]
            return data[start:start + length].rstrip(b'\0').decode()
    return None


def stage(source, root):
    source, root = Path(source).resolve(strict=True), Path(root).resolve()
    if not os.access(source, os.X_OK):
        raise ValueError('runtime source is not executable')
    loader = interpreter(source)
    result = subprocess.run(['ldd', str(source)], capture_output=True, text=True)
    output = result.stdout + result.stderr
    if 'not found' in output:
        raise ValueError('unresolved runtime ELF dependency: ' + output.strip())
    if result.returncode and (loader or not any(
            text in output for text in ('not a dynamic executable', 'statically linked'))):
        raise ValueError('cannot inspect runtime ELF dependencies: ' + output.strip())
    dependencies = set(re.findall(r'(?:=>\s*|^\s*)(/[^\s]+)', output, re.MULTILINE))
    if loader:
        dependencies.add(loader)
    directories = set()
    for path in sorted(dependencies):
        original = Path(path)
        if not original.is_file():
            raise ValueError('missing runtime ELF dependency: ' + path)
        destination = root / path.lstrip('/')
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, destination, follow_symlinks=True)
        directories.add(str(destination.parent))
    destination = root / 'usr/bin/node'
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    # No root/chroot required: execute with the staged loader and library search.
    command = [str(destination), '--version']
    if loader:
        command = [str(root / loader.lstrip('/')), '--inhibit-cache',
                   '--library-path', ':'.join(sorted(directories))] + command
    env = dict(os.environ)
    env.pop('LD_PRELOAD', None)
    env.pop('LD_LIBRARY_PATH', None)
    version = subprocess.run(command, env=env, check=True, capture_output=True, text=True)
    print(f'CoreNAS runtime: {source} -> /usr/bin/node; interpreter={loader}; {version.stdout.strip()}')


if __name__ == '__main__':
    try:
        stage(sys.argv[1], sys.argv[2])
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f'error: runtime staging failed: {error}')
