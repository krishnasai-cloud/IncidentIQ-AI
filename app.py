import json
from contextlib import closing
import streamlit as st
import plotly.graph_objects as go
import core as c

st.set_page_config(page_title="IncidentIQ AI", layout="wide")
import console as ui
from time import perf_counter

samples = {
    "Checkout / connection saturation": """12:02 UTC rollout checkout v42, replicas 8 → 24
12:04 API 503, pool checkout timeout after 5000ms
postgres FATAL remaining connection slots reserved
active connections 197/200, CPU 31%, pool limit 12 per pod""",
    "Workers / restart loop": """03:12 batch queue depth 4500, consumers unavailable
worker-7 Last State OOMKilled, exit 137, restart count 9
RSS 510Mi, container limit 512Mi, batch size changed 100 → 1000""",
    "Gateway / TLS failure": """08:15 ingress returns 502 for inventory
upstream TLS handshake failed: certificate expired at 08:00 UTC
inventory pods ready 6/6, secret rotation job reports permission denied"""
}


def main(db):
    def rows(sql, *p):
        return db.execute(sql, p).fetchall()

    incidents = rows("SELECT * FROM incidents ORDER BY id DESC")
    actions = rows("SELECT * FROM actions ORDER BY id DESC")
    by_id = {x["id"]:x for x in incidents}
    page = ui.shell(db)
    if page=="Settings":
        st.title(page)
        st.code(c.MODEL+" / "+c.BANK)
        st.info("Session status reflects the last request or key presence. No background probes. Each cloud button makes one request. No automatic retries or spending cap.")
        st.caption("Local .env · GROQ_API_KEY / HINDSIGHT_API_KEY · Never paste keys here.")
        return
    if page=="Teach Agent":
        st.title("Teach Agent · guided simulation")
        cases=[
            ("Payment API / exhausted pool","503 checkout. Pool 100/100. Connections remain checked out after exception. Nginx upstream timeout."),
            ("Payment API / retry storm","Payment requests time out after refunds. DB pool 99/100 idle transactions accumulating after errors."),
            ("Payment API / network outage","Payment timeout. Pool 4/100. DNS resolves. TCP SYN retransmits after subnet route change. No database connections established.")]
        stage=st.radio("Stage",[1,2,3],horizontal=True)
        title,evidence=cases[stage-1]
        st.subheader(title)
        st.code(evidence,wrap_lines=True)
        st.info(["Load, then in Recovery Center approve and simulate Nginx restart (Failure, pool still full), then fix connection leak (Success, connections released). Retain both in Memory Explorer.",
                 "Recall in Investigation and compare the proposed response with the earlier fixes.",
                 "Recall again. Check whether reasoning favors route checks over an unrelated pool fix."][stage-1])
        demo={x["demo"]:x for x in incidents if x["demo"]}
        done=sum(bool(x["enriched"]) for k,x in demo.items() if k!=1)
        if 1 in demo:
            taught=[a for a in actions if a["incident"]==demo[1]["id"] and a["synced"]]
            done+=any(a["outcome"]=="Failure" and "nginx" in a["action"].lower() for a in taught) and any(a["outcome"]=="Success" and "leak" in a["action"].lower() for a in taught)
        st.progress(done/3,text=f"{done}/3 stages completed")
        if st.button("Select incident" if stage in demo else "Load simulation"):
            st.session_state.selected=demo[stage]["id"] if stage in demo else c.update(db,
                "INSERT INTO incidents(title,evidence,severity,source,demo) VALUES(?,?,'P1','Simulation',?)",title,evidence,stage)
            st.success(f"Selected #{st.session_state.selected}. Continue via sidebar.")
        return
    if page=="Learning Insights":
        st.title(page)
        st.caption("Stored reflections and verified outcomes · newest incidents first")
        for x in incidents:
            with st.container(border=True):
                st.text(f"#{x['id']} · {x['title']}")
                st.text(x["reflection"] or "No reflection saved. Use Reflect in Investigate Incident.")
                for a in actions:
                    if a["incident"]==x["id"] and a["outcome"]:
                        st.text(f"{a['finished']} · {a['outcome']} · {a['action']} · {a['notes']}")
        return
    if page=="Overview":
        ui.dashboard(incidents,actions)
    if page in ("Overview","Investigate Incident"):
        with st.expander("New incident · manual or simulation",expanded=not incidents):
            st.subheader("New incident")
            source = st.selectbox("Input", ["Manual", *samples])
            title = st.text_input("Service / symptom", "" if source=="Manual" else source, key="t"+source)
            severity = st.select_slider("Severity", ["P3","P2","P1"], value="P2")
            evidence = st.text_area("Timeline, logs and observations", samples.get(source,""),
                                    height=155, key="e"+source, max_chars=12000)
            if st.button("Create incident", type="primary"):
                if title.strip() and evidence.strip():
                    st.session_state.selected = c.update(db, """INSERT INTO incidents
                        (title,severity,evidence,source) VALUES(?,?,?,?)""", title,severity,evidence,
                        "Manual" if source=="Manual" else "Simulation")
                    st.rerun()
                st.warning("Add title and evidence.")
        if page=="Overview":
            return

    if page == "Memory Explorer":
        st.title("Memory Explorer")
        q = st.text_input("Search local outcomes or query Hindsight")
        if q.strip() and st.button("Recall from cloud · 1 call"):
            st.session_state.search = (q, ui.call(c.recall,q))
        if st.session_state.get("search", [None])[0] == q:
            st.json(st.session_state.search[1])
        st.subheader("Recovery journal")
        for a in actions:
            if a["outcome"]:
                x = by_id[a["incident"]]
                text = c.lesson(a,x)
                if q.lower() in text.lower():
                    with st.container(border=True):
                        st.caption(f"#{x['id']} · {a['finished']} UTC · {a['outcome']}")
                        st.text(text)
                        if a["synced"]:
                            st.caption("Retained in incidentiq")
                        elif a["sending"]:
                            st.warning("Retention pending or unconfirmed. Inspect the bank before retrying.")
                            if st.button("Confirmed absent · unlock",key=f"unlock{a['id']}"):
                                c.update(db,"UPDATE actions SET sending=0 WHERE id=? AND synced=0",a["id"])
                                st.rerun()
                        elif st.button("Retain in cloud · 1 call", key=f"sync{a['id']}"):
                            c.update(db,"UPDATE actions SET sending=1 WHERE id=? AND sending=0 AND synced=0",a["id"])
                            ui.call(c.retain,a,x)
                            c.update(db,"UPDATE actions SET synced=1, sending=0, retained=CURRENT_TIMESTAMP WHERE id=?",a["id"])
                            st.rerun()
        return

    st.title(page)
    if not incidents:
        st.info("Create a manual or simulated incident in Overview.")
        return
    if page in ("Incident History","Reports"):
        st.dataframe([dict(id=x["id"],opened=x["created"],title=x["title"],source=x["source"],
                           closed=x["closed"] or "Open") for x in incidents], hide_index=True)
    ids = list(by_id)
    i = st.selectbox("Incident", ids, index=ids.index(st.session_state.selected) if st.session_state.get("selected") in ids else 0,
                     format_func=lambda k:f"#{k} · {by_id[k]['source']} · {by_id[k]['title']}")
    st.session_state.selected = i
    x = by_id[i]
    attempts = [a for a in actions if a["incident"]==i]
    query = f"{x['source']} | {x['severity']} | {x['title']}\n{x['evidence']}"
    st.code(query,wrap_lines=True)
    if page in ("Incident History","Reports"):
        report = f"# Incident #{i}\nOpened {x['created']} UTC · Closed {x['closed'] or 'pending'}\n\n{query}"
        for field in ["baseline","memories","enriched","reflection"]:
            if x[field]:
                report += f"\n\n## {field.title()}\n{x[field]}"
        for a in reversed(attempts):
            report += (f"\n\n## Approved {a['approved']} UTC by {a['operator']}\n{a['action']}"
                       f"\n{a['finished'] or ''} {a['outcome'] or 'Pending'} {a['notes'] or ''}")
        report += "\n\n## Post-mortem\n"+(x["summary"] or "Open")
        st.text(report)
        st.download_button("Download Markdown", report, f"incident-{i}.md")
        return
    ui.workflow(x,actions)
    if x["closed"] and page!="Memory Comparison":
        st.success("Closed · Report available in History")
        return

    def save(field, value):
        c.update(db,f"UPDATE incidents SET {field}=? WHERE id=? AND closed IS NULL",value,i)
        st.rerun()

    def analyze(field,history=""):
        start=perf_counter()
        answer=ui.call(c.investigate,query,history)
        c.update(db,f"UPDATE incidents SET {field}=?,{field}_ms=? WHERE id=? AND closed IS NULL",
                 answer,(perf_counter()-start)*1000,i)
        st.rerun()

    def review(field):
        if x[field]:
            ms=x[field+"_ms"]
            st.caption(f"Groq latency · {ms:.0f} ms" if ms!=None else "Latency unavailable")
            st.caption("Human evaluation · "+(x[field+"_rating"] or "Unrated"))
            rating=st.selectbox("Correctness",["Correct","Partial","Incorrect"],key=f"rating{i}{field}")
            if st.button("Save evaluation",key=f"rate{i}{field}"):
                c.update(db,f"UPDATE incidents SET {field}_rating=? WHERE id=?",rating,i)
                st.rerun()

    st.subheader("Root cause analysis")
    left,right = st.columns(2)
    with left, st.container(border=True):
        st.markdown("#### Standard AI · without memory")
        if not x["closed"] and not x["baseline"] and st.button("Investigate · 1 Groq call"):
            analyze("baseline")
        st.text(x["baseline"] or "Uses the incident evidence alone.")
        review("baseline")
    with right, st.container(border=True):
        st.markdown("#### IncidentIQ AI · Hindsight")
        if not x["closed"] and st.button("Recall outcomes · 1 Hindsight call"):
            memories = ui.call(c.recall,query)
            c.update(db,"UPDATE incidents SET memories=?, enriched=NULL, enriched_ms=NULL, enriched_rating=NULL WHERE id=?",memories,i)
            st.rerun()
        if x["memories"]:
            hits = json.loads(x["memories"])
            st.json(hits)
            if not x["closed"] and hits and not x["enriched"] and st.button("Investigate with recall · 1 Groq call"):
                analyze("enriched",x["memories"])
            if not hits:
                st.info("No matches. Record and retain outcomes in Memory Explorer.")
        st.text(x["enriched"] or "Recall first. Refreshing recall clears this analysis.")
        review("enriched")
    if page=="Memory Comparison":
        return
    if st.button("Reflect on past recoveries · 1 Hindsight call"):
        save("reflection",ui.call(c.reflect,"Which actions helped or failed in similar incidents? "+query))
    if x["reflection"]:
        st.text(x["reflection"])
    st.subheader("Recovery approval")
    for r in rows("SELECT * FROM rejected WHERE incident=?",i):
        st.text(f"Rejected · {r['reviewer']} · {r['risk']} · {r['proposal']}")
    for a in attempts:
        st.caption("Risk · "+(a["risk"] or "Unrated"))
        st.text(f"{a['operator']} · {a['action']} · {a['outcome'] or 'Approved'} · {a['notes'] or ''}")
    if attempts and not attempts[0]["outcome"]:
        aid = attempts[0]["id"]
        outcome = st.radio("Observed result", ["Success","Failure"], index=None,key=f"o{aid}")
        notes = st.text_area("Verification evidence",key=f"n{aid}")
        confirmed=st.checkbox("I executed or simulated this manually",key=f"confirm{aid}")
        if st.button("Record locally",type="primary",disabled=not confirmed):
            c.finish(db,aid,outcome,notes)
            st.rerun()
    else:
        st.caption("Copy or edit a proposal for manual execution. Record results locally, then retain selected outcomes in Memory Explorer.")
        with st.form(f"approve{i}",clear_on_submit=True):
            operator = st.text_input("Reviewer")
            preset = ""
            if x["demo"]==1:
                preset = ("Fix connection leak and release pooled handles. Roll back patch if errors increase."
                          if attempts else "Restart Nginx. Restore previous configuration if unhealthy.")
            action = st.text_area("Reviewed action and rollback",preset,key=f"proposal{i}-{len(attempts)}")
            risk=st.selectbox("Risk",["High","Medium","Low"])
            if st.form_submit_button("Reject"):
                if not operator.strip() or not action.strip():
                    raise ValueError("Enter reviewer and proposal.")
                c.update(db,"INSERT INTO rejected(incident,reviewer,proposal,risk) VALUES(?,?,?,?)",i,operator,action,risk)
                st.rerun()
            if st.form_submit_button("Approve for manual execution"):
                c.approve(db,i,operator,action,risk)
                st.rerun()
        summary = st.text_area("Final impact, verified cause, resolution and prevention",key=f"s{i}")
        if st.button("Close and publish to local History",disabled=not summary.strip()):
            save("summary",summary)


with closing(c.connect()) as connection:
    try:
        main(connection)
    except ValueError as error:
        st.error(str(error))
    except (KeyError,IndexError,TypeError):
        st.error("Unexpected provider response. Check the API schema before retrying.")
