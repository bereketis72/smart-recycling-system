"""Build and run the shared firmware safety core on this PC."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]
zig=ROOT/'data/build_tools/ziglang/zig.exe'
binary=ROOT/'data/control_test.exe'
subprocess.run([str(zig),'c++','-std=c++17','-Wall','-Wextra','-Werror',str(ROOT/'firmware/tests/control_test.cpp'),'-o',str(binary)],check=True)
subprocess.run([str(binary)],check=True)
