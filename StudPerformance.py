import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3

st.set_page_config(page_title="Student Performance Dashboard", layout="wide")
st.title("Student Performance Dashboard")

conn = sqlite3.connect("student_performance.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Gender TEXT,
    Age INTEGER,
    Hours_Studied INTEGER,
    Attendance INTEGER,
    Exam_Score INTEGER
)
""")
conn.commit()

cur.execute("SELECT COUNT(*) FROM students")
if cur.fetchone()[0] == 0:
    csv = pd.read_csv("StudentPerformanceFactors.csv")
    for row in csv.itertuples(index=False):
        cur.execute("""
        INSERT INTO students (Gender, Hours_Studied, Attendance, Exam_Score)
        VALUES (?, ?, ?, ?)
        """, (str(row.Gender), int(row.Hours_Studied), int(row.Attendance), int(row.Exam_Score)))
    conn.commit()

genders = ["Male", "Female"]

def pick(options, value):
    if value in options:
        return options.index(value)
    return 0

def num(value):
    if pd.notnull(value):
        return int(value)
    return 0

df = pd.read_csv("StudentPerformanceFactors.csv")

for col in df.columns:
    if pd.api.types.is_numeric_dtype(df[col]):
        df[col] = df[col].fillna(df[col].median())
    else:
        df[col] = df[col].fillna(df[col].mode()[0])

df["Performance_Category"] = "Needs Improvement"
df.loc[df["Exam_Score"] >= 60, "Performance_Category"] = "Good"
df.loc[df["Exam_Score"] >= 80, "Performance_Category"] = "Excellent"

st.sidebar.header("Filters")
gender = st.sidebar.multiselect("Gender", df["Gender"].unique(), default=df["Gender"].unique())
parental = st.sidebar.multiselect("Parental Involvement", df["Parental_Involvement"].unique(), default=df["Parental_Involvement"].unique())
resources = st.sidebar.multiselect("Access to Resources", df["Access_to_Resources"].unique(), default=df["Access_to_Resources"].unique())
motivation = st.sidebar.multiselect("Motivation Level", df["Motivation_Level"].unique(), default=df["Motivation_Level"].unique())

filtered = df[
    df["Gender"].isin(gender)
    & df["Parental_Involvement"].isin(parental)
    & df["Access_to_Resources"].isin(resources)
    & df["Motivation_Level"].isin(motivation)
]

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Dashboard", "View Records", "Add Student", "Update Student", "Delete Student", "Search Student"]
)

with tab1:
    if filtered.empty:
        st.warning("No students match the selected filters.")
    else:
        st.subheader("Overall Student Statistics")
        c1, c2, c3 = st.columns(3)
        c1.metric("Average Exam Score", round(np.mean(filtered["Exam_Score"]), 2))
        c2.metric("Average Attendance", round(np.mean(filtered["Attendance"]), 2))
        c3.metric("Average Study Hours", round(np.mean(filtered["Hours_Studied"]), 2))

        st.subheader("Visualizations")
        col1, col2 = st.columns(2)

        with col1:
            gender_avg = filtered.groupby("Gender")["Exam_Score"].mean()
            fig, ax = plt.subplots()
            ax.bar(gender_avg.index, gender_avg.values, color=["steelblue", "salmon"])
            ax.set_title("Average Exam Score by Gender")
            ax.set_xlabel("Gender")
            ax.set_ylabel("Average Exam Score")
            st.pyplot(fig)

        with col2:
            category_count = filtered["Performance_Category"].value_counts()
            fig, ax = plt.subplots()
            ax.pie(category_count.values, labels=category_count.index, autopct="%1.1f%%", startangle=90)
            ax.set_title("Performance Category Distribution")
            st.pyplot(fig)

        col3, col4 = st.columns(2)

        with col3:
            fig, ax = plt.subplots()
            ax.hist(filtered["Exam_Score"], bins=20, color="seagreen", edgecolor="black")
            ax.set_title("Distribution of Exam Scores")
            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            st.pyplot(fig)

        with col4:
            fig, ax = plt.subplots()
            ax.scatter(filtered["Hours_Studied"], filtered["Exam_Score"], alpha=0.5, color="purple")
            ax.set_title("Hours Studied vs Exam Score")
            ax.set_xlabel("Hours Studied")
            ax.set_ylabel("Exam Score")
            st.pyplot(fig)

        st.subheader("Average Exam Score by Parental Involvement")
        summary = filtered.groupby("Parental_Involvement")["Exam_Score"].agg(["mean", "min", "max", "count"]).round(2)
        summary.columns = ["Average Score", "Minimum Score", "Maximum Score", "Number of Students"]
        st.dataframe(summary)

with tab2:
    st.subheader("All Student Records")
    st.dataframe(pd.read_sql_query("SELECT * FROM students", conn), use_container_width=True)

with tab3:
    st.subheader("Add New Student")
    with st.form("add_form", clear_on_submit=True):
        a_gender = st.selectbox("Gender", genders)
        a_age = st.number_input("Age", 0, 100, 18)
        a_hours = st.number_input("Hours Studied", 0, 100, 20)
        a_att = st.number_input("Attendance (%)", 0, 100, 80)
        a_score = st.number_input("Exam Score", 0, 100, 70)
        if st.form_submit_button("Add Student"):
            cur.execute("""
            INSERT INTO students (Gender, Age, Hours_Studied, Attendance, Exam_Score)
            VALUES (?, ?, ?, ?, ?)
            """, (a_gender, a_age, a_hours, a_att, a_score))
            conn.commit()
            st.success("Student added with ID " + str(cur.lastrowid))
            st.dataframe(pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(cur.lastrowid,)))

with tab4:
    st.subheader("Update Student")
    u_id = st.number_input("Student ID to Update", min_value=1, step=1)
    u_row = pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(u_id,))
    if u_row.empty:
        st.info("No student found with this ID.")
    else:
        r = u_row.iloc[0]
        with st.form("update_form"):
            u_gender = st.selectbox("Gender", genders, index=pick(genders, r["Gender"]))
            u_age = st.number_input("Age", 0, 100, num(r["Age"]))
            u_hours = st.number_input("Hours Studied", 0, 100, num(r["Hours_Studied"]))
            u_att = st.number_input("Attendance (%)", 0, 100, num(r["Attendance"]))
            u_score = st.number_input("Exam Score", 0, 100, num(r["Exam_Score"]))
            if st.form_submit_button("Update Student"):
                cur.execute("""
                UPDATE students SET Gender = ?, Age = ?, Hours_Studied = ?, Attendance = ?, Exam_Score = ?
                WHERE Student_ID = ?
                """, (u_gender, u_age, u_hours, u_att, u_score, u_id))
                conn.commit()
                st.success("Student ID " + str(u_id) + " updated.")
                st.dataframe(pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(u_id,)))

with tab5:
    st.subheader("Delete Student")
    d_id = st.number_input("Student ID to Delete", min_value=1, step=1)
    d_row = pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(d_id,))
    if d_row.empty:
        st.info("No student found with this ID.")
    else:
        st.dataframe(d_row)
        if st.button("Delete Student"):
            cur.execute("DELETE FROM students WHERE Student_ID = ?", (d_id,))
            conn.commit()
            st.success("Student ID " + str(d_id) + " deleted.")
            st.dataframe(pd.read_sql_query("SELECT * FROM students", conn), use_container_width=True)

with tab6:
    st.subheader("Search Student")
    s_id = st.number_input("Student ID to Search", min_value=1, step=1)
    s_row = pd.read_sql_query("SELECT * FROM students WHERE Student_ID = ?", conn, params=(s_id,))
    if s_row.empty:
        st.warning("No student found with this ID.")
    else:
        st.dataframe(s_row)