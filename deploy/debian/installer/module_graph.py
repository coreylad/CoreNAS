#!/usr/bin/env python3
"""Copy a modules.dep closure as uncompressed modules and dependency-first order."""
from pathlib import Path
import shutil
import subprocess
import sys


def module_name(path):
    return Path(path).name.split('.ko', 1)[0].replace('-', '_')


def resolve(base, requested):
    graph = {}
    for line in (base / 'modules.dep').read_text().splitlines():
        name, deps = line.split(':', 1)
        graph[name] = deps.split()
    names = {module_name(path): path for path in graph}
    builtins = {module_name(p) for p in (base / 'modules.builtin').read_text().splitlines()}
    ordered, visiting, visited = [], set(), set()

    def visit(path):
        if path in visited:
            return
        if path in visiting:
            raise ValueError('cyclic module dependency: ' + path)
        if path not in graph or not (base / path).is_file():
            raise ValueError('missing module dependency: ' + path)
        visiting.add(path)
        for dependency in graph[path]:
            visit(dependency)
        visiting.remove(path)
        visited.add(path)
        ordered.append(path)

    for name in requested:
        name = name.replace('-', '_')
        if name in names:
            visit(names[name])
        elif name not in builtins:
            raise ValueError('module absent from kernel graph: ' + name)
    return ordered


def copy_modules(base, root, requested):
    destination = root / 'lib/modules'
    destination.mkdir(parents=True, exist_ok=True)
    order = []
    for path in resolve(base, requested):
        source = base / path
        target = destination / (module_name(path) + '.ko')
        if source.suffix in ('.zst', '.xz', '.gz'):
            tool = {'.zst': 'zstd', '.xz': 'xz', '.gz': 'gzip'}[source.suffix]
            with target.open('wb') as output:
                subprocess.run([tool, '-dc', str(source)], stdout=output, check=True)
        else:
            shutil.copyfile(source, target)
        order.append(target.name)
    (destination / 'load-order').write_text(''.join(name + '\n' for name in order))


if __name__ == '__main__':
    copy_modules(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
