#!/usr/bin/env python3
"""Read MAČKEJ F-M F9 benchmark CSV; never infer GPU results from headless data."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

COLS=('elapsed_s','frame_ms','mode','economy','window_width','window_height','npc_cars','npc_walkers')
GOAL_MS=1000/30
LIMIT=30000
MODES={'walk','car','bus','train'}


def load(path):
    rows=[]
    with Path(path).open('r',encoding='utf-8-sig',newline='') as stream:
        reader=csv.DictReader(stream)
        if tuple(reader.fieldnames or ())!=COLS:
            raise ValueError('Nesouhlasí hlavička F9 CSV')
        previous=0.0
        for i,row in enumerate(reader,2):
            if i>LIMIT+1:raise ValueError('Příliš mnoho snímků (limit 30 000)')
            try:
                if None in row or any(v is None for v in row.values()):raise ValueError()
                t=float(row['elapsed_s']);ms=float(row['frame_ms']);mode=row['mode'];eco=int(row['economy'])
                w,h,c,p=(int(row[k]) for k in COLS[4:])
                if not all(map(math.isfinite,(t,ms))) or ms<=0 or t<previous or abs(t-previous-ms/1000)>.00011 or mode not in MODES or eco not in (0,1) or w<1 or h<1 or min(c,p)<0:raise ValueError()
            except (TypeError,ValueError) as error:
                raise ValueError(f'Neplatná data na řádku {i}') from error
            rows.append({'elapsed_s':t,'frame_ms':ms,'mode':mode,'economy':eco,'resolution':f'{w}×{h}','npc_cars':c,'npc_walkers':p})
            previous=t
    if not rows:raise ValueError('CSV neobsahuje žádné aktivní snímky')
    return rows


def summarize(rows):
    ordered=sorted(r['frame_ms'] for r in rows)
    n=len(ordered);total=math.fsum(ordered);slow=max(1,math.ceil(n*.01));missed=sum(t>GOAL_MS for t in ordered)
    return {'frames':n,'seconds':total/1000,'average_fps':1000*n/total,'minimum_fps':1000/ordered[-1],
            'one_percent_low_fps':1000*slow/math.fsum(ordered[-slow:]),'p95_ms':ordered[math.ceil(n*.95)-1],
            'max_ms':ordered[-1],'below_30_frames':missed,'below_30_percent':100*missed/n,
            'npc_cars_peak':max(r['npc_cars'] for r in rows),'npc_walkers_peak':max(r['npc_walkers'] for r in rows)}


def report(rows):
    groups=defaultdict(list)
    longest_count=0;longest_ms=0.;current_count=0;current_ms=0.
    for r in rows:
        groups[(r['mode'],r['economy'],r['resolution'])].append(r)
        if r['frame_ms']>GOAL_MS:
            current_count+=1;current_ms+=r['frame_ms']
            if current_count>longest_count or (current_count==longest_count and current_ms>longest_ms):
                longest_count=current_count;longest_ms=current_ms
        else:current_count=0;current_ms=0.
    s=summarize(rows)
    # Full observation only; this cannot certify performance beyond the recording.
    s['observed_30_fps_floor']=s['below_30_frames']==0
    s['roughly_full_30s']=s['seconds']>=29.9
    s['mixed_configuration']=len(groups)>1
    s['longest_below_30_sequence']={'frames':longest_count,'seconds':longest_ms/1000}
    s['worst_frames']=sorted(rows,key=lambda r:r['frame_ms'],reverse=True)[:5]
    s['groups']=[{'mode':k[0],'economy':k[1],'resolution':k[2],**summarize(v)} for k,v in sorted(groups.items())]
    return s


def fmt(s):
    def line(x):
        return (f"{x['seconds']:.2f} s / {x['frames']} snímků • průměr {x['average_fps']:.1f} FPS, "
                f"minimum {x['minimum_fps']:.1f}, 1% low {x['one_percent_low_fps']:.1f}, "
                f"P95 {x['p95_ms']:.2f} ms • pod 30 FPS: {x['below_30_frames']} ({x['below_30_percent']:.1f} %)")
    out=['F9 – naměřené aktivní snímky',line(s)]
    out.append('V tomto záznamu minimum 30 FPS dodrženo.' if s['observed_30_fps_floor'] else 'V tomto záznamu minimum 30 FPS nedodrženo.')
    if not s['roughly_full_30s']:out.append('Záznam je kratší než 30 s; může být ručně ukončený.')
    if s['mixed_configuration']:out.append('Smíšené režimy/nastavení/rozlišení – viz jednotlivé skupiny:')
    for g in s['groups']:
        out.append(f"{g['mode']} / {'úsporná' if g['economy'] else 'normální'} / {g['resolution']}: {line(g)}")
    out.append(f"Nejdelší souvislý propad: {s['longest_below_30_sequence']['frames']} snímků.")
    if s['worst_frames']:
        r=s['worst_frames'][0];out.append(f"Nejpomalejší snímek: {r['frame_ms']:.2f} ms v aktivním čase {r['elapsed_s']:.3f} s, NPC {r['npc_cars']} aut / {r['npc_walkers']} chodců.")
    out.append('Výsledek platí pouze pro zaznamenanou aktivní hru a dané PC; nejde o garanci pro celý svět hry.')
    return '\n'.join(out)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv',type=Path);p.add_argument('--json',action='store_true');args=p.parse_args()
    try:s=report(load(args.csv))
    except (OSError,ValueError) as e:p.error(str(e))
    print(json.dumps(s,ensure_ascii=False,indent=2) if args.json else fmt(s))


if __name__=='__main__':main()
