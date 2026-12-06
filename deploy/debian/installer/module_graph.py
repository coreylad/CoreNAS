#!/usr/bin/env python3
"""Copy a modules.dep closure as uncompressed modules and dependency-first order."""
from pathlib import Path
import argparse
import re
import shutil
import subprocess
import sys


def module_name(path):
    return Path(path).name.split('.ko', 1)[0].replace('-', '_')


# Only legacy USB 2 controller coverage is optional. SATA, USB mass storage,
# virtio and filesystem roots remain required in the build's requested list.
OPTIONAL_HARDWARE = frozenset({'ehci_pci', 'ehci_hcd'})


def metadata_path(path):
    if (not re.fullmatch(r'[A-Za-z0-9_+./-]+\.ko(?:\.(?:xz|gz|zst))?', path)
            or Path(path).is_absolute() or '..' in Path(path).parts):
        raise ValueError('malformed module metadata path: ' + path)
    return path


def resolve(base, requested, optional=()):
    optional = {name.replace('-', '_') for name in optional}
    if not optional <= OPTIONAL_HARDWARE:
        raise ValueError('unsupported optional hardware policy: ' + ', '.join(sorted(optional)))
    graph = {}
    for line in (base / 'modules.dep').read_text().splitlines():
        if line.count(':') != 1:
            raise ValueError('malformed modules.dep record: ' + line)
        name, deps = line.split(':', 1)
        metadata_path(name)
        if name in graph:
            raise ValueError('duplicate modules.dep record: ' + name)
        graph[name] = [metadata_path(dep) for dep in deps.split()]
    names = {module_name(path): path for path in graph}
    if len(names) != len(graph):
        raise ValueError('ambiguous module names in modules.dep')
    builtins = {module_name(metadata_path(p))
                for p in (base / 'modules.builtin').read_text().splitlines()}
    if builtins & names.keys():
        raise ValueError('module listed as both loadable and builtin')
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

    for name in [*requested, *sorted(optional)]:
        name = name.replace('-', '_')
        if name in names:
            visit(names[name])
        elif name in builtins:
            print('kernel builtin: ' + name, file=sys.stderr)
        elif name in optional and name not in {n.replace('-', '_') for n in requested}:
            print('optional hardware unavailable (not builtin): ' + name, file=sys.stderr)
        else:
            raise ValueError('module absent from kernel graph: ' + name)
    return ordered


def copy_modules(base, root, requested, optional=()):
    destination = root / 'lib/modules'
    destination.mkdir(parents=True, exist_ok=True)
    order = []
    for path in resolve(base, requested, optional):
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('root', type=Path)
    parser.add_argument('requested', nargs='+')
    parser.add_argument('--optional-hardware', action='append', default=[])
    args = parser.parse_args()
    copy_modules(args.base, args.root, args.requested, args.optional_hardware)
