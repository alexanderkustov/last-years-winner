"""Refresh embedded historical chart data and no-JS table fallbacks from audits."""
from pathlib import Path
import html,json,re
root=Path(__file__).resolve().parent
def read(name):return json.loads((root/'data'/name).read_text())
def compact(data):
    return {k:data[k] for k in ('start_usd','start_year','end_date','summary')} | {
        'periods':[{'year':p['year'],'partial':p['partial'],'portfolios':{k:{m:v[m] for m in ('next_close','same_close')} for k,v in p['portfolios'].items()}} for p in data['periods']]}
def money(v):return f'${v:,.0f}'
def signed(v):return f'{"+ " if v>=0 else "− "}{abs(v):.2f}%'.replace(' ','')
def label(h):
    names={'AGN-201503':'AGN (old Allergan)','CVC-201606':'CVC (Cablevision)','SE-201702':'SE (Spectra Energy)','TWX-200101':'TWX (Time Warner)','BR-200603':'BR (Burlington Resources)','UST-200901':'UST','EP-201205':'EP (El Paso)'}
    return html.escape(names.get(h['ticker'],h['ticker']))+('†' if 'acquisition_date' in h else '')
def render():
    full=read('backtest.json');recent=read('backtest-2015.json')
    page=root/'index.html';s=page.read_text()
    for sid in ('winner','champions','silver','monkey'):
        def panel(match):
            block=match.group(0)
            block=re.sub(r'(data-hist-summary="([^"]+)"><td>[^<]*</td><td>)[^<]*(</td><td>)[^<]*(</td>)',
                lambda m:m[1]+money(full['summary'][m[2]]['next_close']['value'])+m[3]+f"−{full['summary'][m[2]]['next_close']['max_drawdown_pct']:.1f}%"+m[4],block)
            rows=[]
            for p in full['periods']:
                year=p['year'];pf=p['portfolios'][sid];v=pf['next_close']
                picks=', '.join(map(label,pf['holdings']))
                rows.append(f'<tr data-hist-year="{year}"><td>{year}{"*" if p["partial"] else ""}</td><td class="annual-picks">{picks}</td><td class="annual-return">{signed(v["return_pct"])}</td><td class="annual-value">{money(v["value"])}</td></tr>')
            return re.sub(r'(<table class="hist-annual">.*?<tbody>).*?(</tbody></table>)',lambda m:m[1]+''.join(rows)+m[2],block,flags=re.S)
        s=re.sub(r'<section class="chart-card history-panel" id="hist-'+sid+r'".*?</section>',panel,s,flags=re.S)
    for ident,data in [('historical-config',compact(full)),('historical-2015-config',compact(recent))]:
        payload=json.dumps(data,ensure_ascii=False,separators=(',',':'))
        s=re.sub(r'(<script id="'+ident+r'" type="application/json">).*?(</script>)',lambda m:m[1]+payload+m[2],s,flags=re.S)
    page.write_text(s)
if __name__=='__main__':render()
