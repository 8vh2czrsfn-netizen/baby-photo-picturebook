"""4:3 picture book. Requires Pillow, reportlab and pypdf."""
import argparse, json, io, zipfile
from pathlib import Path
from PIL import Image
from pypdf import PdfReader

def assemble(config,out):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.utils import ImageReader
    import shutil
    cfg=json.loads(config.read_text(encoding="utf-8-sig"))
    pages=cfg["pages"]
    if not pages:
        raise ValueError("Empty book")
    dest=out/"成页"
    dest.mkdir()
    pdf=out/(Path(cfg["title"]).name+".pdf")
    canvas=Canvas(str(pdf),pagesize=(800,600))
    sheet=Image.new("RGB",(820,310*((len(pages)+1)//2)),"linen")
    files=[]
    archive=out/"成页.zip"
    with zipfile.ZipFile(archive,"x") as z:
        for k,page in enumerate(pages):
            if page.get("verified") is not True or not page.get("layout") or not page.get("lines") or not all(x.strip() for x in page["lines"]):
                raise ValueError(f"Review text and layout on page {k+1}")
            src=config.parent/page["img"]
            with Image.open(src) as im:
                if abs(im.width/im.height-4/3)>.002 or im.format not in ("PNG","JPEG") or im.getexif().get(274,1)!=1:
                    raise ValueError(f"Expected upright landscape 4:3 PNG or JPEG: {src}")
                rgb=im.convert("RGB")
                if im.convert("RGBA").getchannel("A").getextrema()[0]!=255:
                    raise ValueError("Require opaque finished artwork")
                f=dest/(f"{k+1:02}"+(".png" if im.format=="PNG" else ".jpg"))
                shutil.copyfile(src,f)
                files.append((src,f))
                z.write(f,f.name)
                sheet.paste(rgb.resize((400,300),Image.Resampling.LANCZOS),(5+k%2*410,5+k//2*310))
                canvas.drawImage(ImageReader(rgb),0,0,800,600)
                canvas.showPage()
    canvas.save()
    reader=PdfReader(pdf)
    if len(reader.pages)!=len(files):
        raise ValueError("Page count mismatch")
    with zipfile.ZipFile(archive) as z:
        for (src,f),page in zip(files,reader.pages):
            obj=next(iter(page["/Resources"]["/XObject"].values())).get_object()
            with Image.open(src) as im:
                if not (z.read(f.name)==f.read_bytes()==src.read_bytes() and obj.get_data()==im.convert("RGB").tobytes() and (obj["/Width"],obj["/Height"])==im.size):
                    raise ValueError(f"Output mismatch: {f.name}")
    (out/"_internal").mkdir(exist_ok=True)
    sheet.save(out/"_internal"/"preview.png")
    print(len(files),"pages verified")

def extract(pdf,out,count):
    reader = PdfReader(pdf)
    n = len(reader.pages)
    if not n or (count and n!=count):
        raise ValueError("Page count mismatch")
    dest = out/"成页"
    dest.mkdir()
    sheet = Image.new("RGB",(820,310*((n+1)//2)),"linen")
    archive = out/"成页.zip"
    with zipfile.ZipFile(archive,"x") as z:
        for k,p in enumerate(reader.pages):
            objs = list(p["/Resources"]["/XObject"].values())
            ops = p.get_contents().operations
            if len(objs)!=1 or [op for _,op in ops if op not in (b'q',b'Q')] != [b'cm',b'Do']:
                raise ValueError("Requires one flattened full-page image")
            matrix = next(args for args,op in ops if op==b'cm')
            if list(map(float,matrix)) != [float(p.mediabox.width),0,0,float(p.mediabox.height),0,0] or p.rotation:
                raise ValueError("Page transform mismatch")
            data = objs[0].get_object().get_data()
            im = Image.open(io.BytesIO(data))
            if im.format!="JPEG" or im.size!=(1600,1200):
                raise ValueError("Expected 1600x1200 JPEG")
            file = dest/f"{k+1:02}.jpg"
            file.write_bytes(data)
            z.write(file,file.name)
            sheet.paste(im.resize((400,300),Image.Resampling.LANCZOS),(5+k%2*410,5+k//2*310))
    with zipfile.ZipFile(archive) as z:
        for i,p in enumerate(reader.pages,1):
            name=f"{i:02}.jpg"
            if not (z.read(name)==(dest/name).read_bytes()==next(iter(p["/Resources"]["/XObject"].values())).get_object().get_data()):
                raise ValueError(f"Mismatch {name}")
    (out/"_internal").mkdir(exist_ok=True)
    sheet.save(out/"_internal"/"preview.png")
    print(n,"pages verified",pdf)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--config",type=Path)
    group.add_argument("--pdf",type=Path)
    parser.add_argument("--outdir",type=Path,required=True)
    args=parser.parse_args()
    args.outdir.mkdir(parents=True,exist_ok=True)
    if any(args.outdir.iterdir()):
        parser.error("Choose an empty output directory")
    if args.pdf: extract(args.pdf,args.outdir,None)
    else: assemble(args.config,args.outdir)
    pages=sorted((args.outdir/"成页").iterdir(),key=lambda path:int(path.stem))
    for i,path in enumerate(pages,1):
        print(f"PAGE {i:02}/{len(pages)} {path.resolve().as_posix()}")
