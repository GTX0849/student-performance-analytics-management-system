import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import sqlite3

df = pd.read_csv("StudentPerformanceFactors.csv")

missing_values = df.isnull().sum()

df["Teacher_Quality"] = df["Teacher_Quality"].fillna(df["Teacher_Quality"].mode()[0])

df["Parental_Education_Level"] = df["Parental_Education_Level"].fillna(df["Parental_Education_Level"].mode()[0])

df["Distance_from_Home"] = df["Distance_from_Home"].fillna(df["Distance_from_Home"].mode()[0])

df["Study_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)

categories = []

for score in df["Exam_Score"]:
    if score >= 80:
        categories.append("Excellent")
    elif score >= 60:
        categories.append("Good")
    else:
        categories.append("Needs_Improvement")

df["Performance_Category"] = categories

st.set_page_config(page_title="Student Performance Analytics and Management System")

st.title("Student Performance Analytics and Management System")


tab1, tab2, tab3 = st.tabs([
    "Data Analysis",
    "Interactive Dashboard",
    "Student Management"
])

with tab1:

    st.header("Dataset Analysis")
    st.subheader("First 10 Student Records")
    st.dataframe(df.head(10))
    st.subheader("Dataset Information")
    st.dataframe(pd.DataFrame({"Data Type": df.dtypes.astype(str),"Non-Null Count": df.count()}))
    st.subheader("NumPy Statistical Analysis")

    scores = df["Exam_Score"].to_numpy()
    hours = df["Hours_Studied"].to_numpy()

    col1, col2, col3 = st.columns(3)
    col1.metric("Mean Exam Score", round(np.mean(scores), 2))
    col2.metric("Median Exam Score", np.median(scores))
    col3.metric("Standard Deviation", round(np.std(scores), 2))
    col1, col2, col3 = st.columns(3)
    col1.metric("Minimum Study Hours", np.min(hours))
    col2.metric("Maximum Study Hours", np.max(hours))
    col3.metric("Students Scoring Above 80", np.sum(scores > 80))


with tab2:

    st.header("Student Performance Dashboard")
    st.subheader("Overall Student Statistics")

    col1, col2, col3 = st.columns(3)
    col1.metric("Average Exam Score", round(df["Exam_Score"].mean(), 2))
    col2.metric("Average Attendance", round(df["Attendance"].mean(), 2))
    col3.metric("Average Study Hours", round(df["Hours_Studied"].mean(), 2))

    st.subheader("Filter Student Records")

    col1, col2, col3, col4 = st.columns(4)
    gender = col1.selectbox("Gender",["All"] + df["Gender"].unique().tolist())
    parental = col2.selectbox("Parental Involvement",["All"] + df["Parental_Involvement"].unique().tolist())
    resources = col3.selectbox("Access to Resources",["All"] + df["Access_to_Resources"].unique().tolist())
    motivation = col4.selectbox("Motivation Level",["All"] + df["Motivation_Level"].unique().tolist())
    filtered = df.copy()

    if gender != "All":
        filtered = filtered[filtered["Gender"] == gender]

    if parental != "All":
        filtered = filtered[filtered["Parental_Involvement"] == parental]

    if resources != "All":
        filtered = filtered[filtered["Access_to_Resources"] == resources]

    if motivation != "All":
        filtered = filtered[filtered["Motivation_Level"] == motivation]

    if not filtered.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Average Exam Score by Gender")
            gender_score = filtered.groupby("Gender")["Exam_Score"].mean()
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.bar(gender_score.index,gender_score.values,color="steelblue")
            ax.set_xlabel("Gender")
            ax.set_ylabel("Average Exam Score")
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.subheader("Performance Category Distribution")
            category = filtered["Performance_Category"].value_counts()
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.pie(category.values,labels=category.index,autopct="%1.1f%%")
            st.pyplot(fig)
            plt.close(fig)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Distribution of Examination Scores")
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.hist(filtered["Exam_Score"],bins=15,color="skyblue",edgecolor="black")
            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.subheader("Hours Studied vs Exam Scores")
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.scatter(filtered["Hours_Studied"],filtered["Exam_Score"],color="green",alpha=0.5)
            ax.set_xlabel("Hours Studied")
            ax.set_ylabel("Exam Score")
            st.pyplot(fig)
            plt.close(fig)

        st.subheader("Parental Involvement Comparative Summary")
        summary = filtered.groupby("Parental_Involvement")["Exam_Score"].mean().reset_index()
        summary.columns = ["Parental Involvement","Average Exam Score"]
        st.dataframe(summary.round(2))

    else:
        st.warning("No students match the selected filters.")

    st.download_button("Download Filtered Records",data=filtered.to_csv(index=False),file_name="filtered_students.csv",mime="text/csv")


conn = sqlite3.connect("student_performance.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS student (Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,Gender TEXT,Age INTEGER,Hours_Studied REAL,Attendance REAL,Exam_Score REAL)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS import_status (imported INTEGER)""")
cursor.execute("SELECT COUNT(*) FROM import_status")

if cursor.fetchone()[0] == 0:

    db_df = df[["Gender","Hours_Studied","Attendance","Exam_Score"]].copy()

    if "Age" in df.columns:
        db_df["Age"] = df["Age"]
    else:
        db_df["Age"] = None

    db_df.to_sql("student",conn,if_exists="append",index=False)
    cursor.execute("INSERT INTO import_status VALUES (?)",(1,))
    conn.commit()

with tab3:
    st.header("Student Database Management")
    
    operation = st.selectbox("Select Operation",["Create", "Read", "Update", "Delete", "Search"])
    if operation == "Create":

        st.subheader("Add New Student")
        with st.form("create_form"):

            gender = st.selectbox("Gender",df["Gender"].unique())
            age = st.number_input("Age", 1, 100)
            hours = st.number_input("Hours Studied", 0.0, 168.0)
            attendance = st.number_input("Attendance", 0.0, 100.0)
            score = st.number_input("Exam Score", 0.0, 101.0)

            if st.form_submit_button("Add Student"):

                cursor.execute("""INSERT INTO student (Gender,Age,Hours_Studied,Attendance,Exam_Score) VALUES (?, ?, ?, ?, ?)""", (gender,age,hours,attendance,score))
                conn.commit()

                st.success("Student added successfully.")

    elif operation == "Read":

        st.subheader("View Student Records")
        records = pd.read_sql_query("SELECT * FROM student", conn)
        st.dataframe(records)

    elif operation == "Update":

        st.subheader("Update Student Details")
        student_id = st.number_input("Enter Student ID",min_value=1,step=1)
        cursor.execute("SELECT * FROM student WHERE Student_ID = ?",(student_id,))
        student = cursor.fetchone()

        if student:

            with st.form(f"update_form_{student_id}"):

                gender = st.text_input("Gender",student[1])
                age = st.number_input("Age", min_value=0, max_value=100, value=int(student[2] or 0))
                hours = st.number_input("Hours Studied", min_value=0.0, max_value=168.0, value=float(student[3]))
                attendance = st.number_input("Attendance", min_value=0.0, max_value=100.0, value=float(student[4]))
                score = st.number_input("Exam Score", min_value=0.0, max_value=101.0, value=float(student[5]))

                if st.form_submit_button("Update Student"):

                    cursor.execute("""UPDATE student SET Gender = ?, Age = ?, Hours_Studied = ?, Attendance = ?, Exam_Score = ? WHERE Student_ID = ? """, ( gender, age if age > 0 else None, hours, attendance, score, student_id ))
                    conn.commit()
                    st.success("Student updated successfully.")

        else:
            st.warning("Student ID not found.")

    elif operation == "Delete":
        st.subheader("Delete Student Record")

        student_id = st.number_input("Enter Student ID", min_value=1, step=1)
        
        if st.button("Delete Student"):
            cursor.execute("DELETE FROM student WHERE Student_ID = ?", (student_id,))
            conn.commit()
            if cursor.rowcount > 0:
                st.success("Student deleted successfully.")
            else:
                st.warning("Student ID not found.")

    elif operation == "Search":

        st.subheader("Search Student by ID")

        student_id = st.number_input("Enter Student ID", min_value=1, step=1)
        if st.button("Search Student"):
            result = pd.read_sql_query("SELECT * FROM student WHERE Student_ID = ?", conn, params=(student_id,))

            if not result.empty:
                st.dataframe(result)
            else:
                st.warning("Student ID not found.")

    if operation in ["Create", "Update", "Delete"]:

        st.subheader("Updated Student Records")
        records = pd.read_sql_query("SELECT * FROM student",conn)
        st.dataframe(records)

conn.close()