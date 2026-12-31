"""Public C401.02 geometrical outline candidates, not an as-built survey.
Pass the externally acquired public PDF. No PDF/photo is stored in this tree.
Do not place any circle automatically; labels, current routes and user
refuge exclusions must be independently verified."""
import hashlib
import json
from pathlib import Path
import sys
import fitz
import numpy as np
project=Path(__file__).resolve().parents[1]
pdf=Path(sys.argv[1])
digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
assert digest=="6ffb3a193a68f59718884374fdde0287181f1e3cde267db60c28aa274a2e6222"
mat=np.array(json.loads((project/"tools/rubik49_user_evidence.json").read_text())["orthoGrid"]["gameToEPSG5514"])
grid=json.loads((project/"tools/rubik50_cad_evidence.json").read_text())["grid"]
inv=np.linalg.inv(mat[:2])
def togame(xy):
    return (np.array(grid["originEPSG5514"])+(np.array(xy)-grid["originPdf"])[::-1]/grid["scalePtsM"]-mat[2])@inv
rows=[]
for d in fitz.open(pdf)[0].get_drawings():
    r=d["rect"]
    if d["color"]==(0.,0.,1.) and len(d["items"])==19 and abs(r.width-5.52)<.24 and abs(r.height-5.52)<.24 and abs(d["width"]-.72)<.01:
        x,z=togame(((r.x0+r.x1)/2,(r.y0+r.y1)/2))
        rows.append({"cadVectorSeq":d["seqno"],"xz":[float(x),float(z)]})
assert len(rows)==19
assert np.linalg.norm(np.array(next(r["xz"] for r in rows if r["cadVectorSeq"]==8714))-[542.603,269.002])<.001
assert np.linalg.norm(np.array(next(r["xz"] for r in rows if r["cadVectorSeq"]==8792))-[549.233,306.986])<.001
print(json.dumps({"source":"Public C401.02 PDF SHA256 "+digest+". Same outline signature as already verified 8714 and 8792. 19 candidates include ancillary and remote signals, not automatic placement.","candidates":rows},indent=2))
