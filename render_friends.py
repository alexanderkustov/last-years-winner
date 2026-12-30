"""Keep the public Friends' Recs manifest, static rows, legend and notes in sync."""
from pathlib import Path
import html, json, re
ROOT=Path(__file__).resolve().parent
e=html.escape

def refresh():
    target=ROOT/"index.html"
    data=json.loads((ROOT/"data/friends.json").read_text())
    page=target.read_text()
    picks=data["picks"]
    all_picks=picks+[{"ticker":"SPY","name":"SPY benchmark","color":"#697384"}]
    rows=[]
    for p in all_picks:
        label=p["name"]+(" · "+p["ticker"] if p["ticker"]!="SPY" else "")
        rows.append(f'<tr data-friend="{e(p["ticker"])}"><td>{e(label)}</td>'+('<td>—</td>'*4)+'</tr>')
    legend=[f'<button type="button" data-friend-series="{e(p["ticker"])}" aria-pressed="true"><i class="swatch" style="--color:{e(p["color"])}"></i>{e(p["ticker"])}</button>' for p in picks]
    legend.append('<span style="align-self:center;font-size:.8rem"><i class="swatch" style="--color:#697384"></i>SPY</span>')
    notes=[]
    for p in picks:
        op=p["opinion"]
        links=' · '.join(f'<a href="{e(src["url"],quote=True)}">{e(src["label"])}</a>' for src in op["sources"])
        notes.append(f'<details class="friend-note" data-opinion="{e(p["ticker"])}"><summary>{e(p["ticker"])} · {e(op["summary"])}</summary><p><strong>Case:</strong> {e(op["bull"])}</p><p><strong>Risk:</strong> {e(op["risk"])}</p><p class="muted">As of {e(op["as_of"])} · {links}</p></details>')
    for key,content in [('rows',rows),('legend',legend),('notes',notes)]:
        pattern=r'(<!-- friends:'+key+r' -->).*?(<!-- /friends:'+key+r' -->)'
        page,n=re.subn(pattern,lambda m:m[1]+"\n"+"\n".join(content)+"\n"+m[2],page,flags=re.S)
        if n!=1:raise ValueError(f"Missing or duplicate {key} marker")
    payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    page,n=re.subn(r'(<script id="friends-config" type="application/json">).*?(</script>)',lambda m:m[1]+payload+m[2],page,flags=re.S)
    if n!=1:raise ValueError("Missing or duplicate config")
    target.write_text(page)
if __name__=="__main__":refresh()
