"""Compare the actual camera C++ resizing implementation with training Pillow."""
from pathlib import Path
import subprocess, json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
zig=ROOT/'data/build_tools/ziglang/zig.exe';binary=ROOT/'data/resize_tool.exe'
subprocess.run([str(zig),'c++','-std=c++17','-O2',str(ROOT/'firmware/tests/resize_tool.cpp'),'-o',str(binary)],check=True)
rng=np.random.default_rng(42);report=[]
for w,h,size in [(320,240,96),(320,240,128),(160,120,128),(96,96,128),(60,80,128),(524,524,128)]:
    rgb=rng.integers(0,256,(h,w,3),dtype=np.uint8)
    raw=ROOT/'data/resize_input.rgb';out=ROOT/'data/resize_output.rgb';raw.write_bytes(rgb.tobytes())
    subprocess.run([str(binary),str(raw),str(out),str(w),str(h),str(size)],check=True)
    actual=np.frombuffer(out.read_bytes(),dtype=np.uint8).reshape(size,size,3)
    expected=np.asarray(Image.fromarray(rgb).resize((size,size),Image.Resampling.BILINEAR))
    difference=np.abs(actual.astype(int)-expected.astype(int))
    record={'width':w,'height':h,'output_size':size,'max_pixel_difference':int(difference.max()),'different_channel_fraction':float((difference>0).mean())}
    report.append(record);assert difference.max()<=1,record
(ROOT/'data/preprocess_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('C++ resize vs Pillow max channel difference <= 1:',report)
