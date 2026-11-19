"""Repository catalog for discovering uncertainty; no assigned research labels."""
from html import escape as h


def render_petclinic(profile):
    def refs(keys):
        return ' · '.join(
            f'<a href="{h(profile["sources"][key]["url"], quote=True)}" '
            f'title="{h(profile["sources"][key]["file"], quote=True)}">'
            f'{h(profile["sources"][key]["label"])}</a>' for key in keys)

    def facts(rows):
        return '<ul>' + ''.join(
            f'<li><b>{h(row["name"])}</b>：{h(row["detail"])}'
            f'<small>{refs(row["refs"])}</small></li>' for row in rows) + '</ul>'

    service_rows = ''.join(
        f'<tr><td>{h(row["name"])}</td><td>{h(row["detail"])}</td>'
        f'<td>{refs(row["refs"])}</td></tr>' for row in profile['services'])
    api_rows = ''.join(
        f'<tr><td>{h(row["method"])}</td><td><code>{h(row["path"])}</code></td>'
        f'<td>{h(row["service"])}<br><code>{h(row["internal"])}</code></td>'
        f'<td>{h(row["meaning"])}</td><td>{refs(row["refs"])}</td></tr>'
        for row in profile['endpoints'])
    boundaries = ''.join(f'<li>{h(text)}</li>' for text in profile['boundaries'])
    return f'''<section id="petclinic-detail">
<h2>Petclinic 详细分析</h2>
<p class="meta">源码核查：{h(profile['date'])} · {h(profile['license'])} · 固定提交 {h(profile['sha'])}</p>
<p>{h(profile['summary'])} {refs(['readme'])}</p>
<p class="note">{h(profile['scope'])}</p>
<h3>功能与服务分工</h3>
<div class="table"><table><thead><tr><th>服务</th><th>功能</th><th>依据</th></tr></thead><tbody>{service_rows}</tbody></table></div>
<h3>服务怎样配合</h3>{facts(profile['flows'])}
<h3>主要接口</h3><p>{h(profile['api_note'])}</p>
<div class="table"><table><thead><tr><th>方法</th><th>网关对外路径</th><th>目标服务／内部路径</th><th>用途与字段</th><th>代码</th></tr></thead><tbody>{api_rows}</tbody></table></div>
<h3>适合从哪里开始发现</h3>{facts(profile['entries'])}
<h3>资料边界与阅读顺序</h3><ul>{boundaries}</ul>
</section>'''


def render_summary(manifest):
    review = manifest['repository_review']
    all_rows = review['rows']
    selection = review['initial_selection']
    by_id = {row['id']: row for row in all_rows}
    petclinic = render_petclinic(manifest['petclinic_review'])

    def name(row):
        return (f'<a href="{h(row["url"], quote=True)}">{h(row["name"])}</a>'
                if row.get('url') else h(row['name']))

    def table(group):
        rows = []
        for row in all_rows:
            if row['group'] != group:
                continue
            rows.append(f'''<tr id="{h(row['id'])}">
<td>{name(row)}<small>{h(row['inspection_status'])}</small></td>
<td>{h(row['function'])}<small>{h(row['architecture'])}</small></td>
<td>REST：{h(row['rest_api'])}<br>AI：{h(row['ai'])}</td>
<td>{h(row['materials'])}</td>
<td>{h(row['boundary'])}</td></tr>''')
        return '<div class="table"><table><thead><tr><th>仓库</th><th>功能与架构</th><th>REST API／AI</th><th>可分析的代码与资料</th><th>使用时需注意</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'

    recommendations = []
    recommended_names = '、'.join(
        f'<a href="#recommend-{h(item["id"], quote=True)}">{h(by_id[item["id"]]["name"])}</a>'
        for item in selection['items'])
    for item in selection['items']:
        row = by_id[item['id']]
        refs = ' · '.join(
            f'<a href="{h(e["url"], quote=True)}">{h(e["label"])}</a>'
            for e in item['sources'])
        recommendations.append(f'''<li id="recommend-{h(item['id'], quote=True)}"><b>{name(row)}</b>：{h(item['reason'])}
<p>{h(item['scope'])}<br>{refs}</p>
<details><summary>阅读重点与边界</summary><p>{h(item['reading_focus'])}</p><p>{h(item['boundary'])}</p><small>固定提交：{h(item['sha'])}</small></details></li>''')

    sources = []
    for row in all_rows:
        if row['group'] == 'screened_only':
            continue
        refs = []
        for e in row['evidence']:
            if e.get('url'):
                refs.append(f'<a href="{h(e["url"], quote=True)}">{h(e["claim"])}</a>')
            else:
                refs.append(h(f'{e["file"]} L{e["start"]}：{e["claim"]}'))
        sources.append(f'<li><b>{h(row["name"])}</b>：' + '；'.join(refs) + '</li>')

    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>不确定性发现与建模：候选仓库简报</title>
<style>
:root{{color-scheme:light;--ink:#243641;--muted:#566a73;--line:#dce5e6;--accent:#136568}}
*{{box-sizing:border-box}}body{{margin:0;background:#f5f7f6;color:var(--ink);font:15px/1.75 system-ui,-apple-system,"PingFang SC",sans-serif}}
main{{max-width:1440px;margin:auto;padding:32px 28px 50px}}h1{{font-size:28px;line-height:1.4;margin:10px 0 16px}}h2{{font-size:20px;margin:0 0 14px}}p{{margin:12px 0}}a{{color:var(--accent);text-underline-offset:3px}}small,.meta{{color:var(--muted);font-size:12px}}small{{display:block;margin-top:6px}}section{{background:white;border:1px solid var(--line);border-radius:8px;padding:22px;margin-top:22px}}.table{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;min-width:1040px;font-size:14px;table-layout:fixed}}th,td{{text-align:left;vertical-align:top;padding:13px 11px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}}th{{background:#edf4f2}}th:nth-child(1){{width:14%}}th:nth-child(2){{width:20%}}th:nth-child(3){{width:15%}}th:nth-child(4){{width:21%}}th:nth-child(5){{width:30%}}tr:last-child td{{border-bottom:0}}details{{margin-top:20px}}summary{{cursor:pointer;font-weight:600}}li{{margin:9px 0}}footer{{margin-top:24px;font-size:14px}}.note{{border-left:3px solid var(--accent);padding-left:14px}}
@media(max-width:650px){{main{{padding:20px 14px}}section{{padding:14px}}h1{{font-size:24px}}}}
@media print{{body{{background:white}}main{{padding:0}}section{{border:0;padding:10px 0}}table{{min-width:0;font-size:10px}}small{{font-size:9px}}tr{{break-inside:avoid}}}}
#petclinic-detail table{{table-layout:auto;min-width:720px}}#petclinic-detail th:nth-child(n){{width:auto}}#petclinic-detail li{{margin:14px 0}}section{{scroll-margin-top:16px}}code{{font-size:0.9em;overflow-wrap:anywhere}}h3{{font-size:17px;margin:24px 0 10px}}
</style></head><body><main>
<div class="meta">开题与毕业论文选库 · {review['date']} · 版本记录：原有项目 {review['source_snapshot_date']}，补充的四个项目 2026-10-13</div>
<h1>不确定性发现与建模：候选仓库简报</h1>
<p class="note"><strong>优先推荐：{recommended_names}。</strong><br>{h(selection['recommendation'])}</p>
<p><a href="#petclinic-detail">Petclinic 详细分析：功能、服务关系、主要接口与源码入口</a></p>
<p>清单共 20 个项目，供开题和毕业论文选取案例。先看功能、服务架构、接口和可取得的资料，再从中发现不确定性，分析影响与传播关系并建模。</p>
<p class="note">论文提供概念和建模依据。选库时不预设不确定性的类别、性质，也不按类别覆盖率排序。本阶段只整理资料，未增加部署或业务测试。</p>
<section id="initial-selection"><h2>四个优先推荐仓库：理由与代码入口</h2>
<p>{h(selection['basis'])}</p>
<ol>{''.join(recommendations)}</ol><p class="meta">{h(selection['deferred'])}</p></section>
{petclinic}
<section><h2>候选仓库</h2>{table('candidate')}</section>
<section><h2>已有参照</h2><p class="meta">这两个项目已用于研究设计和案例说明。</p>{table('reference')}</section>
<details><summary>另外三个初筛项目</summary>{table('screened_only')}</details>
<section><h2>资料说明</h2>
<p>研究材料包括原始代码、接口契约、配置、业务文档，以及可取得的数据和执行记录。发现结果须给出证据，说明影响如何传播。资料不足时保留未知，不用人工分类补齐答案。</p>
<p>附录中的人工分析、组件测试和研究假设可用于设计实验、比较结果，经独立核查后才能作为标准答案。已分析过的案例不能当作完全未知的评价样本；旧分类仅供回溯。</p>
<p class="meta">表中分别记录 REST API、AI 和微服务特征，多容器部署不等于微服务架构。固定版本、许可和资料链接见完整清单。</p>
<details><summary>固定版本的源码与官方资料</summary><ul>{''.join(sources)}</ul></details>
</section>
<footer><a href="research-details.html">源码证据与测试记录</a> · <a href="repository-candidates.json">完整清单</a> · <a href="reproduce.txt">复现说明</a> · <a href="research-evidence.zip">证据包</a></footer>
</main></body></html>'''
