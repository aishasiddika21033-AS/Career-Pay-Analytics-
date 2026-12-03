# Career Pay Analytics - a small web app (Streamlit)
# Part 1: filters and charts.  Part 2: the question bot.
import pandas as pd
import streamlit as st
from job_bot import answer          # the same bot you tested in Colab

st.set_page_config(page_title="Career Pay Analytics", layout="wide")

SKILLS = ["python", "sql", "aws", "machine_learning", "excel", "power_bi", "tableau"]


@st.cache_data
def load_data():
    return pd.read_csv("jobs_for_bot.csv")


df = load_data()

st.title("Career Pay Analytics")
st.caption("About 15,160 US job postings with salary (Sep 9 to Oct 26, 2026). "
           "Results show links between pay and role, workplace or skills, not proof of cause.")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
roles = st.sidebar.multiselect("Role", sorted(df.role.unique()), default=sorted(df.role.unique()))
places = st.sidebar.multiselect("Workplace type", sorted(df.workplace.unique()),
                                default=sorted(df.workplace.unique()))
need = st.sidebar.multiselect("Posting must mention skill", SKILLS)

view = df[df.role.isin(roles) & df.workplace.isin(places)]
for s in need:
    view = view[view[s] == 1]

# ---------- Numbers ----------
c1, c2, c3 = st.columns(3)
c1.metric("Postings", f"{len(view):,}")
if len(view) > 0:
    c2.metric("Average salary (USD)", f"${view.salary.mean():,.0f}")
    c3.metric("Median salary (USD)", f"${view.salary.median():,.0f}")
else:
    c2.metric("Average salary (USD)", "-")
    c3.metric("Median salary (USD)", "-")
if 0 < len(view) < 30:
    st.warning("Fewer than 30 postings match. Be careful: small samples are not reliable.")

# ---------- Charts ----------
tab1, tab2, tab3 = st.tabs(["Salary by role", "Salary by workplace", "Skill pay gap"])

with tab1:
    if len(view) > 0:
        st.bar_chart(view.groupby("role").salary.mean().sort_values(), horizontal=True)
    else:
        st.info("No postings match the filters.")

with tab2:
    if len(view) > 0:
        st.bar_chart(view.groupby("workplace").salary.mean().sort_values(), horizontal=True)
    else:
        st.info("No postings match the filters.")

with tab3:
    st.write("Average salary with the skill minus average salary without it "
             "(uses the role and workplace filters).")
    base = df[df.role.isin(roles) & df.workplace.isin(places)]
    gaps = {}
    for s in SKILLS:
        has, no = base[base[s] == 1].salary, base[base[s] == 0].salary
        if len(has) >= 30 and len(no) >= 30:
            gaps[s] = has.mean() - no.mean()
    if gaps:
        st.bar_chart(pd.Series(gaps).sort_values(), horizontal=True)
    else:
        st.info("Not enough postings for this filter.")

# ---------- Bot ----------
st.divider()
st.subheader("Ask the Job Pay Bot")
st.caption("Examples: average salary for python | how many remote jobs | "
           "which role pays most | compare sql")
question = st.text_input("Your question")
if question:
    st.success(answer(question))

with st.expander("How does the bot work?"):
    st.write("1. It finds known words (roles, workplace types, skills) in your question. "
             "2. It filters the data with pandas. 3. It calculates the answer. "
             "It is a rule-based bot, not an AI language model.")
