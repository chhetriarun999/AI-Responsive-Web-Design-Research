from pathlib import Path
import csv
from PIL import Image, ImageChops
root=Path(__file__).resolve().parents[1]
with (root/'results'/'screenshot-comparison.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['condition','viewport','reference_size','actual_size','pixel_identical'])
    for name in ['original','A-code-only','B-code-plus-screenshots']:
        for width in [390,768,1440]:
            a=Image.open(root/'screenshots'/'reference'/f'{width}px.png').convert('RGB'); b=Image.open(root/'screenshots'/name/f'{width}px.png').convert('RGB')
            same=a.size==b.size and ImageChops.difference(a,b).getbbox() is None
            w.writerow([name,width,str(a.size),str(b.size),same]); print(name,width,same)
