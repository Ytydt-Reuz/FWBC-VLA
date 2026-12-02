"""Build homepage SVG charts from the submitted manuscript's Table 2.

Run from any directory. Pass --check-manuscript path/to/main.tex to verify
all 80 rates against the original LaTeX table before rendering.
"""
from pathlib import Path
import argparse, csv, html, json, os, re
os.environ.setdefault('MPLCONFIGDIR', '/tmp/fwbc-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/charts'
DATA = {
    'source': 'Submitted manuscript, Table 2; stage definitions in Section 5.2.',
    'trials_per_task': 25,
    'reporting': 'Observed stage success proportions from one selected checkpoint per method, fixed across rollouts.',
    'methods': ['OpenVLA', 'StarVLA', 'OpenPI 0.5', 'GR00T N1.6', 'ACP', 'ForceVLA', 'FWBC-GT', 'FWBC-VLA'],
    'tasks': [
        {'id': 'wiping', 'name': 'Whiteboard wiping', 'stages': ['Approach', 'Pick', 'Wiping', 'Place', 'Leave'],
         'rates': [[60,48,4,0,0], [64,56,12,0,0], [80,28,20,12,12], [76,36,8,0,0], [72,64,44,20,20], [84,68,36,24,24], [84,84,76,60,60], [88,84,76,64,64]]},
        {'id': 'door', 'name': 'Door opening', 'stages': ['Approach', 'Grasp', 'Manipulate', 'Push', 'Cross'],
         'rates': [[16,8,0,0,0], [20,12,0,0,0], [80,40,12,0,0], [76,32,8,0,0], [72,44,12,4,4], [76,56,24,12,12], [88,84,64,48,48], [92,84,64,52,52]]}
    ]
}
PLOT_INDICES = [i for i, method in enumerate(DATA['methods']) if method != 'FWBC-GT']
COLORS = ['#8495ad', '#ae7f9b', '#d59038', '#897db2', '#3b8a89', '#6c91b6', '#34465e', '#2674d9']
MARKERS = ['x', '+', '^', 'v', 's', 'd', 'D', 'o']
STYLES = [':', '--', '-.', ':', '--', '-.', '--', '-']
BG = '#ffffff'; INK = '#405773'; GRID = '#e1ebf5'


def validate(manuscript=None):
    for task in DATA['tasks']:
        assert len(task['rates']) == len(DATA['methods']) == 8
        for rates in task['rates']:
            assert len(rates) == len(task['stages']) == 5
            assert all(0 <= n <= 100 and n % 4 == 0 for n in rates)
            assert all(a >= b for a, b in zip(rates, rates[1:]))
    if manuscript:
        source = Path(manuscript).read_text()
        source = source[source.index(r'\textbf{Whiteboard Wiping}'):source.index(r'\label{tab:real-world-comparison}')]
        source = re.sub(r'\\textbf\{([^{}]+)\}', r'\1', source)
        rows = []
        for line in source.splitlines():
            parts = [p.strip() for p in line.replace('\\\\','').split('&')]
            if len(parts) == 6 and parts[0] in DATA['methods']:
                rows.append((parts[0], [int(p) for p in parts[1:]]))
        expected = [(method, rates) for t in DATA['tasks'] for method, rates in zip(DATA['methods'], t['rates'])]
        assert rows == expected, (rows, expected)
        print('Verified all 80 rates against manuscript Table 2.')


def base_axes(fig, rect):
    ax = fig.add_axes(rect)
    ax.set_facecolor(BG)
    ax.set_ylim(0, 105)
    ax.set_yticks(range(0, 101, 20))
    ax.set_yticklabels([str(v) for v in range(0, 101, 20)])
    ax.set_ylabel('Success rate (%)', fontsize=9.5, labelpad=8)
    ax.grid(axis='y', color=GRID, linewidth=.7)
    ax.set_axisbelow(True)
    ax.tick_params(axis='both', colors=INK, labelsize=9, length=0, pad=9)
    for edge in ['top', 'right', 'left']: ax.spines[edge].set_visible(False)
    ax.spines['bottom'].set_color('#c4d5e7')
    return ax


def save(fig, name):
    fig.savefig(OUT / (name+'.svg'), facecolor=BG, metadata={'Date': None, 'Creator': 'FWBC-VLA; manuscript Table 2'})
    svg = OUT / (name+'.svg')
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    preview = ROOT.parent / 'artifacts/homepage-task-results-20261202'
    preview.mkdir(parents=True, exist_ok=True)
    fig.savefig(preview / (name+'.png'), dpi=180, facecolor=BG)
    plt.close(fig)


def render():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in ['plus-jakarta-sans-400.ttf', 'plus-jakarta-sans-600.ttf']:
        font_manager.fontManager.addfont(str(ROOT / 'assets/fonts' / f))
    plt.rcParams.update({'font.family': 'Plus Jakarta Sans', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': INK, 'svg.fonttype': 'path', 'svg.hashsalt': 'fwbc-table2-v1'})
    for task in DATA['tasks']:
        fig = plt.figure(figsize=(5.7, 3.75), facecolor=BG)
        ax = base_axes(fig, [.12, .18, .83, .73]); ax.set_xlim(-.12, 4.18)
        for i in PLOT_INDICES:
            method, rates = DATA['methods'][i], task['rates'][i]
            line, = ax.plot(range(5), rates, color=COLORS[i], linestyle=STYLES[i], marker=MARKERS[i],
                    markersize=5.5 if i==7 else 4.4, linewidth=2.7 if i==7 else 1.3,
                    markeredgewidth=1.2, markerfacecolor=BG if i<7 else COLORS[i],
                    label=method, clip_on=False, zorder=3+i)
            line.set_gid(f'series-{i}-line')
        ax.set_xticks(range(5)); ax.set_xticklabels([f'S{i+1}\n{stage}' for i,stage in enumerate(task['stages'])], fontsize=8.8)
        for x,y in enumerate(task['rates'][-1]):
            label = ax.annotate(f'{y}%', (x,y), xytext=(0,11), textcoords='offset points', ha='center', va='bottom', color=COLORS[-1], fontsize=9.5, fontweight=600, zorder=30)
            label.set_gid(f'series-7-label-{x}')
        save(fig, task['id']+'-stages')
        fig = plt.figure(figsize=(5.7, 3.75), facecolor=BG)
        ax = base_axes(fig, [.12, .18, .83, .73])
        ax.set_xlim(-.65, len(PLOT_INDICES)-.35)
        labels = ['Open\nVLA', 'Star\nVLA', 'OpenPI\n0.5', 'GR00T\nN1.6', 'ACP', 'Force\nVLA', 'FWBC\nGT', 'FWBC\nVLA']
        for position, i in enumerate(PLOT_INDICES):
            value = task['rates'][i][-1]
            bar, = ax.bar(position, value, width=.65, color=COLORS[i], zorder=3)
            bar.set_gid(f'series-{i}-bar')
            label = ax.text(position, value+2.5, f'{value}%', ha='center', va='bottom', fontsize=9,
                    color=COLORS[i] if i==7 else INK, fontweight=600 if i==7 else 400)
            label.set_gid(f'series-{i}-label')
        ax.set_xticks(range(len(PLOT_INDICES))); ax.set_xticklabels([labels[i] for i in PLOT_INDICES], fontsize=7.6)
        for i, label in zip(PLOT_INDICES, ax.get_xticklabels()):
            label.set_gid(f'series-{i}-tick')
        save(fig, task['id']+'-final')
    fig = plt.figure(figsize=(10.6, 4.25), facecolor=BG)
    ax = base_axes(fig, [.075, .16, .895, .75]); ax.set_xlim(-.58, 1.58)
    x = np.arange(2); width = .088
    for position, i in enumerate(PLOT_INDICES):
        positions = x + (position-(len(PLOT_INDICES)-1)/2)*width
        vals = [task['rates'][i][-1] for task in DATA['tasks']]
        bars = ax.bar(positions, vals, width=width*.86, color=COLORS[i], zorder=3, edgecolor=COLORS[i], linewidth=.5)
        for pos,val in zip(positions, vals):
            ax.text(pos,val+2.5,f'{val}%',ha='center',va='bottom',fontsize=9,color=COLORS[i] if i==7 else INK,fontweight=600 if i==7 else 400)
    ax.set_xticks(x);ax.set_xticklabels(['Whiteboard wiping · Leave (S5)', 'Door opening · Cross (S5)'], fontsize=10)
    save(fig, 'final-stage-success')
    (OUT/'table2-stage-success.json').write_text(json.dumps(DATA,indent=2)+'\n')
    with (OUT/'table2-stage-success.csv').open('w') as f:
        w=csv.writer(f, lineterminator='\n');w.writerow(['task','method','stage','stage_name','success_rate_percent','successes','rollouts'])
        for task in DATA['tasks']:
            for method,rates in zip(DATA['methods'],task['rates']):
                for j,(stage,rate) in enumerate(zip(task['stages'],rates)):
                    w.writerow([task['name'],method,j+1,stage,rate,rate//4,25])


def html_fragments():
    legends=[]
    marker_shapes = ['<path d="m10 3 8 8m0-8-8 8"/>', '<path d="M14 2v10M9 7h10"/>', '<path d="m14 2 5 9H9Z"/>', '<path d="m9 3 5 9 5-9Z"/>', '<rect x="10" y="3" width="8" height="8"/>', '<path d="m14 2 4 5-4 5-4-5Z"/>', '<path d="m14 2 5 5-5 5-5-5Z"/>', '<circle cx="14" cy="7" r="4"/>']
    for i in PLOT_INDICES:
        method = DATA['methods'][i]
        dash_patterns = ['1 2', '4 2', '5 2 1 2', '1 2', '4 2', '5 2 1 2', '4 2', '']
        dash = f' stroke-dasharray="{dash_patterns[i]}"' if dash_patterns[i] else ''
        legends.append(f'<button type="button" class="chart-legend-item" data-method="{i}" aria-pressed="false" aria-label="Highlight {html.escape(method)} in all charts"><svg viewBox="0 0 28 14" fill="none" stroke="{COLORS[i]}" stroke-width="1.6" aria-hidden="true"><path d="M0 7h28"{dash}/>{marker_shapes[i]}</svg>{html.escape(method)}</button>')
    tables=[]
    for task in DATA['tasks']:
        head=''.join(f'<th scope="col">S{i+1}<br>{name}</th>' for i,name in enumerate(task['stages']))
        rows=[]
        for method,rates in zip(DATA['methods'],task['rates']):
            cls=' class="ours"' if method=='FWBC-VLA' else ''
            rows.append(f'<tr{cls}><th scope="row">{method}</th>'+''.join(f'<td>{v}%</td>' for v in rates)+'</tr>')
        tables.append(f'<h4>{task["name"]}</h4><div class="table-shell" tabindex="0" role="region" aria-label="{task["name"]} stage values"><table><caption class="sr-only">{task["name"]}, all five stages, Table 2</caption><thead><tr><th scope="col">Method</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    page=ROOT/'index.html';s=page.read_text()
    for key,content in [('stage-method-legend',''.join(legends)), ('stage-data-tables',''.join(tables))]:
        pattern = rf'<!-- {key} -->.*?<!-- /{key} -->'
        assert len(re.findall(pattern,s,re.S))==1, key
        s=re.sub(pattern,lambda m:f'<!-- {key} -->{content}<!-- /{key} -->',s,flags=re.S)
    page.write_text(s)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check-manuscript');args=parser.parse_args()
    validate(args.check_manuscript);render();html_fragments()
    print('Generated stage lines and final-stage bars, audit CSV/JSON and accessible tables.')
