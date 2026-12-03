"""
Job Pay Bot - a tiny question-answering bot for the Career Pay Analytics data.
How it works (3 steps, no AI model needed):
  1. Read the question and look for known words (roles, workplace types, skills).
  2. Use those words to filter the table with pandas.
  3. Work out the answer (average, count, gap) and print it.
Run:  python job_bot.py        (needs pandas, and jobs_for_bot.csv in the same folder)
"""
import pandas as pd

df = pd.read_csv("jobs_for_bot.csv")

# Words the bot understands. Add your own words here to teach it more.
ROLES = {"data scientist": "Data Scientist / ML", "data science": "Data Scientist / ML",
         "machine learning engineer": "Data Scientist / ML",
         "data engineer": "Data Engineer", "analyst": "Analyst",
         "software": "Software / Engineering", "engineer": "Software / Engineering",
         "sales": "Sales / Marketing", "marketing": "Sales / Marketing",
         "healthcare": "Healthcare", "nurse": "Healthcare"}
PLACES = ["remote", "hybrid", "onsite"]
SKILLS = {"python": "python", "power bi": "power_bi", "tableau": "tableau",
          "machine learning": "machine_learning", "aws": "aws", "excel": "excel", "sql": "sql"}


def find_filters(q):
    """Step 1: find roles, workplace and skills mentioned in the question."""
    role = next((v for k, v in ROLES.items() if k in q), None)
    place = next((p for p in PLACES if p in q), None)
    skills = [col for name, col in SKILLS.items() if name in q]
    return role, place, skills


def apply_filters(role, place, skills):
    """Step 2: keep only the rows that match."""
    sub = df
    if role:
        sub = sub[sub.role == role]
    if place:
        sub = sub[sub.workplace == place]
    for s in skills:
        sub = sub[sub[s] == 1]
    return sub


def describe(role, place, skills):
    parts = [p for p in [role, place] if p] + ["mentioning " + " + ".join(skills)] * bool(skills)
    return ", ".join(parts) if parts else "all postings"


def answer(question):
    """Step 3: decide what is being asked and reply."""
    q = question.lower()
    role, place, skills = find_filters(q)
    sub = apply_filters(role, place, skills)
    label = describe(role, place, skills)

    if any(w in q for w in ["how many", "count", "number of"]):
        return f"There are {len(sub):,} postings ({label})."

    if any(w in q for w in ["compare", "gap", "extra", "more with", "difference"]) and skills:
        base = apply_filters(role, place, [])
        has = base[base[skills[0]] == 1].salary
        no = base[base[skills[0]] == 0].salary
        return (f"With {skills[0]}: ${has.mean():,.0f} (n={len(has):,}). Without: ${no.mean():,.0f} "
                f"(n={len(no):,}). Gap: ${has.mean() - no.mean():+,.0f}.")

    if any(w in q for w in ["which role", "best paying", "highest", "top paying", "most"]):
        top = apply_filters(None, place, skills).groupby("role").salary.agg(["mean", "count"])
        top = top[top["count"] >= 30].sort_values("mean", ascending=False).head(3)
        lines = [f"  {r}: ${row['mean']:,.0f} (n={int(row['count'])})" for r, row in top.iterrows()]
        return "Best paying roles (groups with 30+ postings):\n" + "\n".join(lines)

    if len(sub) == 0:
        return "No postings match that. Try fewer filters."
    note = "  (Small sample, be careful.)" if len(sub) < 30 else ""
    return f"Average salary ({label}): ${sub.salary.mean():,.0f} from {len(sub):,} postings.{note}"


if __name__ == "__main__":
    print("Job Pay Bot. Ask about pay by role, workplace or skill. Type 'quit' to stop.")
    print("Examples: average salary for python | how many remote jobs | which role pays most | compare sql")
    while True:
        text = input("\nYou: ").strip()
        if text.lower() in ("quit", "exit", ""):
            break
        print("Bot:", answer(text))
