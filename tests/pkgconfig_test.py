import os
import pathlib
import shlex
import subprocess
import sys
import tempfile


with tempfile.TemporaryDirectory() as root:
    subprocess.run(['meson', 'install', '-C', sys.argv[1], '--destdir', root, '--no-rebuild'], check=True)
    pc_files = list(pathlib.Path(root).rglob('igsc.pc'))
    assert len(pc_files) == 1, f'expected one installed igsc.pc, found {pc_files}'
    env = dict(os.environ, PKG_CONFIG_PATH=str(pc_files[0].parent), PKG_CONFIG_SYSROOT_DIR=root)
    flags = subprocess.check_output(['pkg-config', '--cflags', '--libs', 'igsc'], env=env, text=True)
    source = pathlib.Path(root, 'consumer.c')
    source.write_text('#include <stddef.h>\n#include <igsc_lib.h>\n'
                      'int main(void) { return igsc_device_init_by_device(NULL, NULL); }\n')
    subprocess.run([*sys.argv[2:], str(source), *shlex.split(flags), '-o', str(pathlib.Path(root, 'consumer'))], check=True)
