"""Streamlit frontend only. The live Railway FastAPI service performs retrieval."""
import requests
import streamlit as st

API_URL = "https://releasedesk-ai-production.up.railway.app"
st.set_page_config(page_title="ReleaseDesk AI | Engineering Knowledge Workspace",page_icon="↳",layout="wide",initial_sidebar_state="expanded")
st.markdown("""
<style>
:root{--rd-ink:#13283e;--rd-teal:#087d70;--rd-soft:#e8f5f1;}
[data-testid="stAppViewContainer"]{background:#f4f7fb}
[data-testid="stMainBlockContainer"]{padding:2rem 2.4rem 3rem;max-width:1440px}
[data-testid="stSidebar"]{background:#102940}
[data-testid="stSidebar"] *{color:#eef6fc!important}
[data-testid="stSidebar"] a{color:#7bdfc7!important}
[data-testid="stSidebar"] button,[data-testid="stSidebar"] [data-testid="stLinkButton"] a{background:#1d4056!important;border:1px solid #416478!important;color:#effbf8!important}
[data-testid="stSidebar"] button:hover,[data-testid="stSidebar"] [data-testid="stLinkButton"] a:hover{background:#29566b!important}
.rd-brand{font-size:22px;letter-spacing:-.7px;font-weight:800;line-height:1.2;margin-bottom:10px}
.rd-label{font-size:10px;letter-spacing:2px;color:#9ac9c7!important;text-transform:uppercase;font-weight:700}
.rd-hero{background:linear-gradient(115deg,#102e49 4%,#164f50 100%);padding:34px 36px 31px;color:#f2fff9;border-radius:19px;box-shadow:0 13px 25px #13294014;position:relative;overflow:hidden}
.rd-hero:after{content:"";position:absolute;width:280px;height:280px;border:1px solid #a3ead429;border-radius:50%;right:-60px;top:-95px;box-shadow:0 0 0 32px #9af0d60a,0 0 0 65px #9af0d608;pointer-events:none}
.rd-hero h1{font-size:35px;line-height:1.15;font-weight:750;letter-spacing:-1.1px;color:#fff;margin:8px 0 10px;padding:0}
.rd-hero p{color:#dce7ec;margin:0;max-width:700px;font-size:15px}
.rd-kicker{color:#93decc;font-size:11px;letter-spacing:1.7px;text-transform:uppercase;font-weight:750}
[data-testid="stMetric"]{background:white;border:1px solid #dbe4eb;border-radius:13px;padding:17px;box-shadow:0 8px 25px #12274008}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid #dbe4eb!important;border-radius:15px!important}
.stButton button[kind="primary"]{background:#087d70;border-color:#087d70;color:white;font-weight:700}
.stButton button[kind="primary"]:hover{background:#065e54;border-color:#065e54;color:white}
.stButton button{border-radius:8px}
[data-testid="stTextArea"] textarea{background:#fbfdff;border:1px solid #d1dee6}
h2,h3{letter-spacing:-.4px;color:#18344b} .rd-foot{color:#6b7b8f;font-size:12px;margin-top:8px}
@media(max-width:700px){[data-testid="stMainBlockContainer"]{padding:1rem}.rd-hero{padding:23px}.rd-hero h1{font-size:26px}[data-testid="stMetric"]{padding:10px}}
</style>""",unsafe_allow_html=True)

@st.cache_data(ttl=45,show_spinner=False)
def get_health():
    response=requests.get(API_URL+"/health",timeout=12)
    response.raise_for_status()
    health=response.json()
    response=requests.get(API_URL+"/documents",timeout=12)
    response.raise_for_status()
    return health,response.json()

def ask_backend(question):
    response=requests.post(API_URL+"/ask",json={"question":question,"top_k":3},timeout=25)
    response.raise_for_status()
    data=response.json()
    if not isinstance(data.get("answer"),str) or not isinstance(data.get("sources"),list):
        raise ValueError("Unexpected API response")
    return data

with st.sidebar:
    st.markdown('<div class="rd-brand">↳ ReleaseDesk <span style="color:#65debd">AI</span></div><div class="rd-label">Engineering operations</div>',unsafe_allow_html=True)
    st.divider()
    st.markdown("**01 · Policy assistant**")
    st.markdown("02 · Knowledge base")
    st.markdown("03 · API documentation")
    st.divider()
    st.caption("EVIDENCE FIRST")
    st.write("Public, fictional software-house policies. This app never deploys code, writes documents or grants approvals.")
    st.link_button("Open FastAPI Swagger ↗",API_URL+"/docs",use_container_width=True)
    st.link_button("GitHub source ↗","https://github.com/malikshehryarali40/releasedesk-ai",use_container_width=True)
    if st.button("Refresh connection",use_container_width=True):
        get_health.clear()
        st.rerun()

st.markdown('<section class="rd-hero"><div class="rd-kicker">AI-powered policy retrieval • Live workspace</div><h1>Find the policy.<br>Make the right call.</h1><p>Get source-grounded answers to release, incident, security and support questions without searching through a stack of documents.</p></section>',unsafe_allow_html=True)
try:
    health,docs=get_health()
    connected=health.get("status")=="ok"
except (requests.RequestException,ValueError):
    health,docs={},[]
    connected=False
cols=st.columns(4,gap="small")
cols[0].metric("Knowledge documents",health.get("documents","—"))
cols[1].metric("Indexed sections",health.get("chunks","—"))
cols[2].metric("Answer engine","Extractive" if health.get("mode")=="extractive" else "Gemini" if health.get("mode")=="gemini" else "—")
cols[3].metric("Live API","Connected" if connected else "Unavailable")

if "rd_question" not in st.session_state: st.session_state.rd_question=""
if "rd_result" not in st.session_state: st.session_state.rd_result=None
def choose(prompt): st.session_state.rd_question=prompt

left,right=st.columns([1.5,1],gap="medium")
with left:
    with st.container(border=True):
        st.subheader("Ask ReleaseDesk")
        st.caption("Choose a sample prompt or write your own question.")
        a,b=st.columns(2)
        samples=[("Rollback criteria","When should we roll back a release?"),("P1 response","What is the P1 acknowledgement time?"),("Secret handling","Where should we store API keys?"),("Scope changes","How do we handle scope changes?")]
        for i,(label,prompt) in enumerate(samples):
            (a if i%2==0 else b).button(label,on_click=choose,args=(prompt,),use_container_width=True,key=f"example_{i}")
        question=st.text_area("Your question",key="rd_question",height=114,max_chars=500,placeholder="Who needs to approve a production deployment?")
        if st.button("Ask policy assistant →",type="primary",use_container_width=True):
            st.session_state.rd_result=None
            if len(question.strip())<3:
                st.warning("Enter a meaningful question (at least 3 characters).")
            else:
                with st.spinner("Retrieving policy evidence from Railway…"):
                    try:
                        st.session_state.rd_result=ask_backend(question.strip())
                    except requests.Timeout:
                        st.error("The API took too long. Try again; the free service may be waking up.")
                    except (requests.RequestException,ValueError):
                        st.error("The backend request failed. Check the question or refresh the connection.")
        st.divider()
        st.subheader("Policy answer")
        result=st.session_state.rd_result
        if result:
            st.caption("Question: "+result["question"])
            if result.get("status")=="not_found":
                st.warning("Insufficient evidence")
            else:
                st.success("Grounded policy answer")
            st.write(result["answer"])
            st.caption(f'{len(result["sources"])} retrieved source(s) · {result.get("mode","unknown")} engine · live FastAPI response')
        else:
            st.info("Answers and their evidence will appear after you ask a question.")
with right:
    with st.container(border=True):
        st.subheader("Evidence")
        st.caption("Relevance scores rank passages; they are not confidence probabilities.")
        result=st.session_state.rd_result
        if result and result["sources"]:
            for i,source in enumerate(result["sources"],1):
                with st.container(border=True):
                    st.markdown(f'**Source {i}**')
                    st.write(source["section"])
                    st.caption(source["title"])
                    score=max(0.0,min(1.0,float(source["score"])))
                    st.progress(score,text=f"Retrieval relevance: {score:.0%}")
                    with st.expander("Inspect original passage",expanded=i==1):
                        st.write(source["text"])
        elif result:
            st.caption("No matching source passages.")
        else:
            st.caption("Retrieved policy passages appear here.")
    with st.container(border=True):
        st.subheader("Knowledge base")
        if docs:
            for doc in docs:
                st.write(doc["title"].replace("-"," ").title()+f" · {doc['chunks']} indexed sections")
        else:
            st.warning("Knowledge base is temporarily unavailable.")
        st.caption("Fictional training corpus; no confidential documents.")
st.divider()
st.caption("ReleaseDesk AI · Python, FastAPI, Pydantic, TF-IDF, Streamlit · AI Engineering Bootcamp. Public demo does not substitute for employer policy.")
