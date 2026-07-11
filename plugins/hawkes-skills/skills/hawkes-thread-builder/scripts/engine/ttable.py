from scipy import stats
def t_table(hi_df, hi_area, tail_note):
    areas=[0.10,0.05,0.025,0.01,0.005]
    head="".join(f'<th scope="col" style="{("background:#cfe8f5;" if a==hi_area else "")}padding:3px 8px;border:1px solid #bbb;">t<sub>{a}</sub></th>' for a in areas)
    body=""
    for df in list(range(1,31)):
        rowhl = "background:#cfe8f5;" if df==hi_df else ""
        cells=""
        for a in areas:
            tv=stats.t.ppf(1-a,df)
            cell_hl = "background:#fff3b0;font-weight:700;" if (df==hi_df and a==hi_area) else rowhl
            cells+=f'<td style="{cell_hl}padding:3px 8px;border:1px solid #bbb;text-align:center;">{tv:.3f}</td>'
        body+=f'<tr><th scope="row" style="{rowhl}padding:3px 8px;border:1px solid #bbb;">{df}</th>{cells}</tr>'
    return (f'<div style="max-height:260px;overflow:auto;border:1px solid #ccc;border-radius:6px;margin:6px 0;">'
      f'<table class="data-table" style="border-collapse:collapse;font-size:13px;"><caption style="padding:4px;font-weight:600;">Critical values of the t-distribution (upper-tail area)</caption>'
      f'<thead><tr><th scope="col" style="padding:3px 8px;border:1px solid #bbb;">df</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'
      f'<p>{tail_note}</p>')
