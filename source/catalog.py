# SPDX-License-Identifier: GPL-3.0-or-later
"""Package the project's small Markdown vocabulary for local, offline reading."""
from pathlib import Path
from html import escape
import re, json
root=Path(__file__).resolve().parents[1]
files={'atlas/README.md':'三园地形','flora/README.md':'草木与水生植物'}
for label in '扇子湖 扇湖草木 大宫门 正大光明 九洲清晏 万方安和 东岸 值房陈设 小舟 蓬岛瑶台 方壶胜境 海岳开襟 西洋楼 鉴碧亭 三园林地 岸汀 材质 檐铃 绮春园新景 正觉寺 生肖水法 机汲与锡海 步行复核 园墙 近邻 西岸林下 荷塘 西山地形 园外田野 日影与室内采光 画面对照 成片核对 两部视频的镜头核对 影像与工程参考 行人 序曲 影片'.split():
    files['research/'+label+'.md']=label
def article(src):
    def link(m):
        title,href=m.groups()
        if href.startswith(('https://','http://')):
            return '<a target="_blank" rel="noopener noreferrer" href="'+href+'">'+title+'</a>'
        path=(src.parent/href).resolve().relative_to(root).as_posix()
        if path in files:return '<button data-doc="'+path+'">'+title+'</button>'
        if path.endswith(('.png','.svg')):return '<a target="_blank" rel="noopener" href="'+path+'">'+title+'</a>'
        return '<span title="'+path+'">'+title+'</span>'
    def inline(s):
        s=escape(s)
        s=re.sub(r'\[([^\]]+)\]\(((?:[^()]|\([^()]*\))*)\)',link,s)
        s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
        return re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    out=[];tab=False;pre=False
    for text in [*src.read_text().splitlines(),'']:
        raw=text
        text=text.strip()
        if text in ('<details>','</details>'):out.append(text);continue
        if text.startswith('<summary>') and text.endswith('</summary>'):
            out.append('<summary>'+inline(text[9:-10])+'</summary>');continue
        if text.startswith('```'):
            out.append('</pre>' if pre else '<pre>');pre=not pre;continue
        if pre:out.append(escape(raw)+'\n');continue
        if text.startswith('|'):
            f='td' if tab else 'th'
            if not tab:out.append('<div class="table"><table>');tab=True
            cells=text.strip('|').split('|')
            if all(re.fullmatch('[-: ]+',x) for x in cells):continue
            out.append('<tr>'+''.join(f'<{f}>'+inline(x.strip())+f'</{f}>' for x in cells)+'</tr>');continue
        if tab:out.append('</table></div>');tab=False
        if not text:continue
        if text.startswith('#'):
            kind='h2' if text.startswith('# ') else 'h3'
            out.append(f'<{kind}>'+inline(text.lstrip('# '))+f'</{kind}>')
        elif text.startswith('- '):out.append('<p class="detail">'+inline(text[2:])+'</p>')
        else:out.append('<p>'+inline(text)+'</p>')
    return ''.join(out)
records={k:[v,article(root/k)] for k,v in files.items()}
dest=root/'.work/web';dest.mkdir(exist_ok=True,parents=True)
(dest/'catalog.json').write_text(json.dumps(records,ensure_ascii=False))
print(len(records),'research notes indexed')
