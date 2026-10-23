from pathlib import Path
import re, subprocess
ROOT=Path(__file__).resolve().parents[1]
for name in ('index','model','dashboard'):
    text=(ROOT/'web'/f'{name}.html').read_text(encoding='utf-8')
    script='\n'.join(re.findall(r'<script>(.*?)</script>',text,re.S))
    path=ROOT/'data'/f'{name}_syntax.js'
    path.write_text(script,encoding='utf-8')
    subprocess.run(['node','--check',str(path)],check=True)
print('All three web scripts syntax OK')
