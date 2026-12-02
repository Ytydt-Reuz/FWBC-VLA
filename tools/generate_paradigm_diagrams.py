"""Readable website re-layout of the manuscript's three paradigm diagrams.

Source: Introduction, Figure 'Comparison of VLA loco-manipulation paradigms'.
Native SVG keeps labels and arrows sharp; the original paper image is retained.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets/diagrams'
CONTROL = '#637992'
CONTACT = '#8663af'
FEEDBACK = '#ce784c'

def text(x, y, value, size=13, fill='#304760', weight=400):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(value)}</text>'

def box(x, y, w, h, label, fill, stroke, color='#304760', size=15):
    lines=label.split('\n')
    result=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
    baseline=y+h/2+5-(len(lines)-1)*9
    return result+''.join(text(x+w/2,baseline+18*i,line,size,color,600) for i,line in enumerate(lines))

def arrow(d, kind='control', end=True):
    color={'control':CONTROL,'contact':CONTACT,'feedback':FEEDBACK}[kind]
    dash='' if kind=='control' else ' stroke-dasharray="4 4"'
    marker=f' marker-end="url(#{kind}-arrow)"' if end else ''
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round"{dash}{marker}/>'

def tokens(center, y, count, color, size=15):
    width=count*size+(count-1)*5
    return ''.join(f'<rect x="{center-width/2+i*(size+5)}" y="{y}" width="{size}" height="{size}" rx="2" fill="{color}"/>' for i in range(count))

def robot():
    return '''<g transform="translate(180 422)" fill="#fff" stroke="#445a74" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
<rect x="-37" y="18" width="74" height="14" rx="6" fill="#f0f5fa"/>
<path d="M-4 18V10L-18-6 5-23 23-5M23-5 31 5M27 1 24 7M31 5 35 2" fill="none"/>
<circle cx="-18" cy="-6" r="3.7"/><circle cx="5" cy="-23" r="3.7"/><circle cx="-4" cy="10" r="3.7"/>
<path d="M-26 32-31 42M-9 32-11 42M9 32 11 42M26 32 31 42"/>
<circle cx="-31" cy="48" r="6.5"/><circle cx="-11" cy="48" r="6.5"/><circle cx="11" cy="48" r="6.5"/><circle cx="31" cy="48" r="6.5"/>
</g>'''

def physical_inputs():
    return (text(57,394,'Contact',11,CONTACT)+arrow('M30 405V446H137','contact')+
            text(301,394,'Body load',11,CONTACT)+arrow('M310 405V459H223','contact'))

def controller():
    return box(45,315,270,49,'Whole-body controller','#e3eeff','#85aee5','#24528e',15)+arrow('M180 364V389')

def baseline(force=False):
    s=''
    if force:
        for x,label,color,count in [(77,'Vision','#c2ccd8',4),(180,'Instruction','#bdd6a3',3),(283,'Force','#efb58b',3)]:
            s+=text(x,29,label,12)+tokens(x,47,count,color,13)
            s+=arrow(f'M{x} 62V83H180V99')
    else:
        for x,label,color in [(111,'Vision','#c2ccd8'),(248,'Instruction','#bdd6a3')]:
            s+=text(x,29,label,12)+tokens(x,47,4,color,13)+arrow(f'M{x} 62V83H180V99')
    s+=box(54,100,252,49,'VLA model','#52637b','#52637b','#fff',17)
    s+=arrow('M180 149V171')+text(180,194,'Arm actions' if force else 'Arm + base actions',13)
    s+=tokens(180,210,5,'#8daedc',17)+arrow('M180 228V314')
    if force:
        s+=arrow('M224 446H340V125H306','feedback')
        s+='<rect x="269" y="201" width="83" height="44" rx="5" fill="#fff"/>'
        s+=text(311,217,'Contact',11,FEEDBACK)+text(311,233,'feedback',11,FEEDBACK)
    s+=controller()+physical_inputs()+robot()+text(180,497,'Robot–environment interaction',11,'#6a7e96')
    return s

def ours():
    # Sensorless feedback reaches both the action and compensation pathways.
    s=arrow('M137 446H16V57H63','contact')
    s+=arrow('M224 446H347V246H339','feedback')
    s+=box(64,34,252,46,'Interaction estimator','#e5f1ff','#8eb8e9','#285b96',15)
    s+=text(190,23,'HSR-Force · sensorless',11,'#607a98')
    s+=arrow('M120 80V114')+arrow('M282 80V114')
    s+=box(57,115,126,27,'Force tokens','#ffeadc','#e7b48b',size=12)
    s+=box(219,115,126,27,'Body-load proxy','#fff5d8','#dec784',size=11.5)
    s+=arrow('M120 142V159')+arrow('M282 142V214')
    s+=box(48,160,144,50,'','#52637b','#52637b','#fff',15)
    s+=text(120,181,'VLA model',15,'#fff',600)
    s+=text(120,200,'Vision + instruction',10,'#dfe7f1')
    s+=arrow('M120 210V239')
    s+=box(48,240,144,41,'Action adaptation','#e8f2e1','#a5c294',size=13)
    s+=box(219,215,120,66,'Compensation\ngenerator','#e8f2e1','#a5c294',size=13)
    s+=arrow('M120 281V300H139V314')+arrow('M282 281V300H231V314')
    s+=controller()+physical_inputs()+robot()
    s+='<rect x="292" y="283" width="66" height="30" rx="4" fill="#fff"/>'
    s+=text(325,295,'Robot',10,FEEDBACK)+text(325,308,'feedback',10,FEEDBACK)
    s+=text(180,497,'Robot–environment interaction',11,'#6a7e96')
    return s

def save(name,title,description,body):
    markers=''.join(f'<marker id="{kind}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 10 5 0 10Z" fill="{color}"/></marker>' for kind,color in [('control',CONTROL),('contact',CONTACT),('feedback',FEEDBACK)])
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 510" width="360" height="510" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<defs>{markers}</defs><rect width="360" height="510" fill="#fff"/>
<g font-family="Arial, Helvetica, sans-serif">{body}</g></svg>'''
    (OUT/name).write_text(svg+'\n')

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    save('paradigm-kinematic.svg','Kinematic VLA','Vision and instruction lead to nominal task commands and whole-body control, without explicit interaction feedback.',baseline())
    save('paradigm-arm-force.svg','Arm-centric force-aware VLA','Contact feedback informs the VLA for manipulation, without a dedicated body compensation pathway.',baseline(True))
    save('paradigm-fwbc.svg','FWBC-VLA','Sensorless interaction estimation supplies force tokens to task actions and load features to body compensation before whole-body execution.',ours())
    print('Generated three aligned native SVG paradigm diagrams.')
