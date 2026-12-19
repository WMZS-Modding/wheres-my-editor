import PyInstaller.__main__
import os
import sys
import platform
import glob

print(f'platform: {platform.system()}')

# PyInstaller's tkinter hook fails to locate Tcl/Tk data on some Python
# builds (e.g. 3.13+/3.14, especially in venvs), producing a frozen app
# that crashes with: Tcl data directory ".../_tcl_data" not found.
# Pointing TCL_LIBRARY/TK_LIBRARY at the real script directories fixes it.
def _find_tcl_tk_dir(name : str, marker : str) -> str | None:
    prefixes = []
    for prefix in (sys.prefix, sys.base_prefix, sys.exec_prefix, sys.base_exec_prefix):
        if prefix and prefix not in prefixes:
            prefixes.append(prefix)

    patterns = [
        os.path.join('tcl', f'{name}*'),
        os.path.join('lib', f'{name}*'),
        os.path.join('share', 'tcltk', f'{name}*'),
    ]

    for prefix in prefixes:
        for pattern in patterns:
            for match in sorted(glob.glob(os.path.join(prefix, pattern))):
                if os.path.isfile(os.path.join(match, marker)):
                    return match
    return None

tcl_library = os.environ.get('TCL_LIBRARY') or _find_tcl_tk_dir('tcl', 'init.tcl')
tk_library = os.environ.get('TK_LIBRARY') or _find_tcl_tk_dir('tk', 'tk.tcl')

if tcl_library:
    os.environ['TCL_LIBRARY'] = tcl_library
if tk_library:
    os.environ['TK_LIBRARY'] = tk_library

print(f'TCL_LIBRARY={tcl_library}')
print(f'TK_LIBRARY={tk_library}')

options = [
    'src/main.py',
    '--icon=src/assets/images/icon_256x256.ico',
    f'--add-data=src/assets{os.pathsep}assets',
    '--collect-all=tkinter',
    '--name=wme',
    '--onefile',
]

debug = False

args = sys.argv
if len(args) > 1:
    args = args[1:]

    for index in range(len(args)):
        arg = args[index]

        if arg in ['-d', '--debug']:
            debug = True
        elif arg in ['-o', '--output']:
            options.append(f"--distpath={os.path.join('./dist', args[index + 1])}")
            options.append(f"--workpath={os.path.join('./build', args[index + 1])}")

if debug:
    options.append('--console')
else:
    options.append('--windowed')

print(f'{options = }')
# time.sleep(1)

PyInstaller.__main__.run(options)