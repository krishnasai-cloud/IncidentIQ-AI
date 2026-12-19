from collections import Counter
from datetime import timedelta, datetime, timezone
import streamlit as st
import plotly.graph_objects as go
import core as c

pages = ["Overview","Investigate Incident","Recovery Center","Teach Agent","Memory Explorer",
         "Memory Comparison","Learning Insights","Incident History","Reports","Settings"]
icons = "⌂ ⌕ ⛨ ◇ ▤ ◫ ◈ ◷ ▧ ⚙".split()
cyan, purple, green, red = "#00D4FF","#a78bfa","#10B981","#EF4444"


def shell(db):
    st.html((c.ROOT/"theme.html").read_text(encoding="utf8"))
    with st.sidebar:
        st.html('<h2>◈ IncidentIQ <span style="color:#00D4FF">AI</span></h2>')
        st.caption("SELF-LEARNING INCIDENT AGENT")
        page = st.radio("Workspace",pages,format_func=lambda p: icons[pages.index(p)]+"   "+p,
                        key="page",label_visibility="collapsed")
        st.caption("LOCAL CONSOLE   /   UTC")
        st.warning("Redact secrets. Cloud actions send data externally. Manual recovery only.")
    config = c.dotenv_values(c.ROOT/".env",interpolate=False)
    status = []
    for key,label in [("HINDSIGHT","Hindsight Cloud"),("GROQ","Groq API")]:
        state = st.session_state.get(key,"Unverified" if config.get(key+"_API_KEY") else "No key")
        status.append(f"<div class='chip'>{label}<br><small>● {state}</small></div>")
    db.execute("SELECT 1").fetchone()
    st.html("""<div class="hero"><div><b>◈ Incident<span>IQ AI</span></b><br>Self-Learning Incident Response Agent
    <br><i>Every failure makes the system smarter.</i></div>"""+"".join(status)+
    "<div class='chip'>SQLite<br><small>● Ready</small></div></div>")
    return page


def call(fn,*args):
    key = "GROQ" if fn==c.investigate else "HINDSIGHT"
    with st.spinner("Processing "+fn.__name__+"…",show_time=True):
        try:
            data = fn(*args)
        except Exception:
            st.session_state[key]="Last call failed"
            raise
        st.session_state[key]="Last call OK"
        return data


def workflow(x,actions):
    a = [r for r in actions if r["incident"]==x["id"]]
    ai = x["baseline"] or x["enriched"]
    done = [True,x["memories"],ai,ai,a,any(r["synced"] for r in a),x["reflection"]]
    steps = ["Incident input","Hindsight Recall","Groq reasoning","Root cause analysis","Human approval","Hindsight Retain","Learning · Reflect"]
    st.html('<div class="flow">'+ ' → '.join(
        f'<div class="{"lit" if flag else "idle"}"><b>{symbol}</b>{step}</div>'
        for symbol,step,flag in zip("▧◈∞⌕☑▤✧",steps,done))+'</div>')


def chart(title,fig):
    with st.container(border=True):
        st.markdown("**"+title+"**")
        if fig is None:
            st.caption("No matching records yet")
            return
        fig.update_layout(height=184,margin=dict(t=6,b=8,l=8,r=8),paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)",font_color="#cbdfff",showlegend=True,
                          legend=dict(font_size=11),yaxis_gridcolor="#20334b")
        st.plotly_chart(fig,theme=None,config={"displayModeBar":False})


def ring(values,colors):
    counts=Counter(values)
    if counts:
        fig=go.Figure(go.Pie(labels=[f"{k}  {counts[k]}" for k in colors],values=[counts[k] for k in colors],
                             marker_colors=list(colors.values()),hole=.74,sort=False,textinfo="none"))
        return fig.add_annotation(text=str(len(values)),showarrow=False,font_size=23,x=.5,y=.5)


def area(days,values,color,name):
    return go.Figure(go.Scatter(x=days,y=values,line=dict(color=color,width=3),mode="lines+markers",
                     name=name,showlegend=False,fill="tozeroy",
                     fillgradient=dict(type="vertical",colorscale=[[0,"rgba(0,0,0,0)"],[1,color]])))


def dashboard(xs,actions):
    active=[x for x in xs if not x["closed"]]
    finished=[a for a in actions if a["outcome"] and (a["notes"] or "").strip()]
    stored=[a for a in actions if a["synced"]]
    timings=[x[k] for x in xs for k in ("baseline_ms","enriched_ms") if x[k]!=None]
    rate=sum(a["outcome"]=="Success" for a in finished)/len(finished) if finished else None
    cards=[("Total incidents",len(xs)),("Active incidents",len(active)),("Critical · open P1",sum(x["severity"]=="P1" for x in active)),
           ("Resolved",len(xs)-len(active)),("Stored memories",len(stored)),("Memory assisted",sum(bool(x["enriched"]) for x in xs)),
           ("Verified success",f"{rate:.0%}" if rate!=None else "—"),
           ("Avg. Groq time",f"{sum(timings)/len(timings)/1000:.1f}s" if timings else "—")]
    st.html('<div class="kpis">'+''.join(f'<div style="--tone:{color}"><b>{icon}</b>{label}<strong>{value}</strong></div>'
            for (label,value),color,icon in zip(cards,[cyan,purple,red,green,purple,cyan,green,purple],"▤ϟ⚠✓◉◈◎◷"))+'</div>')
    st.caption("Includes simulations · Stored = confirmed local retains · Success = engineer-reported outcomes with evidence · Latency = saved Groq calls")
    day=datetime.now(timezone.utc).date()
    days=[str(day-timedelta(days=i)) for i in reversed(range(7))]
    a,b,d=st.columns([1,1.2,1])
    with a:
        chart("Incident severity",ring([x["severity"] for x in xs],{"P1":red,"P2":"#ff9944","P3":"#149aff"}))
    with b:
        counts=Counter(x["created"][:10] for x in xs)
        chart("Incident trends · 7 days",area(days,[counts[t] for t in days],cyan,"Incidents"))
    with d:
        chart("Recovery outcomes",ring([x["outcome"] or "Pending" for x in actions],{"Success":green,"Failure":red,"Pending":"#8398b8"}))
    a,b=st.columns([1.6,1])
    with a,st.container(border=True):
        st.markdown("**AI Incident Response Workflow · latest**")
        if xs:
            workflow(xs[0],actions)
        else:
            st.caption("Create an incident to begin tracking stages.")
    with b,st.container(border=True):
        st.markdown("**Learning Insights · Reflect**")
        st.text(next((x["reflection"][:320] for x in xs if x["reflection"]),"No reflections recorded."))
    with a:
        st.markdown("**Recent incidents · UTC**")
        if xs:
            st.dataframe([dict(ID=x["id"],Opened=x["created"],Incident=x["title"],Severity=x["severity"],
                               Status="Resolved" if x["closed"] else "Active") for x in xs[:5]],hide_index=True)
    with b:
        chart("Memory growth · cumulative dated retains",area(days,[sum(a["retained"][:10]<=t for a in stored if a["retained"]) for t in days],purple,"Retained"))
    services=Counter(x["title"].split("/")[0].strip() for x in xs)
    chart("Service reliability · incident resolution % by title prefix (not uptime)",
          go.Figure(go.Bar(x=list(services),y=[100*sum(bool(x["closed"]) and x["title"].split("/")[0].strip()==s for x in xs)/n for s,n in services.items()],marker_color=cyan,showlegend=False)) if xs else None)
    with st.expander("Incident timeline"):
        for x in xs[:12]:
            st.text(f"{x['created']}   #{x['id']}   {x['title']}   →   {x['closed'] or 'Open'}")

