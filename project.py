
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Student Academic Management",
    page_icon="🎓",
    layout="wide"
)

FILE = "students.csv"

SUBJECTS = ["Python", "Java", "DBMS", "Statistics", "Computer Networks"]

COLUMNS = [
    "Student ID", "Name", "Course", "Semester",
    *SUBJECTS, "Average", "Grade", "Attendance"
]


# LOAD AND SAVE DATA
def load_data():
    if os.path.exists(FILE):
        return pd.read_csv(FILE, dtype={"Student ID": str})
    return pd.DataFrame(columns=COLUMNS)


def save_data(data):
    data.to_csv(FILE, index=False)


if "students" not in st.session_state:
    st.session_state.students = load_data()

df = st.session_state.students


# CALCULATE GRADE
def calculate_grade(avg):
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 40:
        return "D"
    else:
        return "F"


# CREATE STUDENT RECORD
def create_record(sid, name, course, semester, marks, attendance):
    average = round(float(np.mean(marks)), 2)

    record = {
        "Student ID": sid,
        "Name": name,
        "Course": course,
        "Semester": semester,
        "Average": average,
        "Grade": calculate_grade(average),
        "Attendance": attendance
    }

    for i, subject in enumerate(SUBJECTS):
        record[subject] = marks[i]

    return record


# SIDEBAR
st.sidebar.title("🎓 Student Portal")
st.sidebar.write("Academic Record Management")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Student",
        "View Records",
        "Update Student",
        "Delete Student",
        "Academic Analytics"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Student Academic Management System")


# DASHBOARD
if menu == "Dashboard":

    st.title("🎓 Student Academic Dashboard")
    st.write("Welcome to Student Academic Record Management System")

    if len(df) > 0:
        total = len(df)
        average = np.mean(df["Average"].astype(float))
        highest = np.max(df["Average"].astype(float))
        attendance = np.mean(df["Attendance"].astype(float))
    else:
        total = 0
        average = 0
        highest = 0
        attendance = 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Students", total)
    c2.metric("Average Marks", f"{average:.2f}")
    c3.metric("Highest Average", f"{highest:.2f}")
    c4.metric("Attendance", f"{attendance:.2f}%")

    st.divider()
    st.subheader("Recent Student Records")

    if total > 0:
        st.dataframe(df.tail(5), use_container_width=True)
    else:
        st.info("No student records found. Add a student first.")


# CREATE - ADD STUDENT
elif menu == "Add Student":

    st.title("➕ Add New Student")

    with st.form("add_form"):

        sid = st.text_input("Student ID")
        name = st.text_input("Student Name")

        course = st.selectbox(
            "Course",
            ["B.Tech CSE", "B.Tech AIML", "BCA", "MCA", "BBA"]
        )

        semester = st.selectbox(
            "Semester",
            [1, 2, 3, 4, 5, 6, 7, 8]
        )

        st.subheader("Subject Marks")

        marks = []

        col1, col2 = st.columns(2)

        with col1:
            for subject in SUBJECTS[:3]:
                marks.append(
                    st.number_input(
                        subject, 0, 100, 0
                    )
                )

        with col2:
            for subject in SUBJECTS[3:]:
                marks.append(
                    st.number_input(
                        subject, 0, 100, 0
                    )
                )

        attendance = st.number_input(
            "Attendance (%)",
            min_value=0.0,
            max_value=100.0,
            value=75.0
        )

        submit = st.form_submit_button("Add Student")

        if submit:

            if not sid.strip() or not name.strip():
                st.error("Please enter Student ID and Name.")

            elif df["Student ID"].astype(str).eq(sid.strip()).any():
                st.error("Student ID already exists.")

            else:
                record = create_record(
                    sid.strip(), name.strip(), course,
                    semester, marks, attendance
                )

                new_df = pd.concat(
                    [df, pd.DataFrame([record])],
                    ignore_index=True
                )

                st.session_state.students = new_df
                save_data(new_df)

                st.success("Student added successfully!")
                st.rerun()


# READ - VIEW RECORDS
elif menu == "View Records":

    st.title("📋 Student Records")

    if len(df) > 0:

        search = st.text_input("Search by ID or Name")

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["Student ID"].astype(str).str.contains(
                    search, case=False, na=False
                ) |
                filtered["Name"].str.contains(
                    search, case=False, na=False
                )
            ]

        courses = ["All"] + sorted(df["Course"].dropna().unique().tolist())

        selected_course = st.selectbox(
            "Filter by Course", courses
        )

        if selected_course != "All":
            filtered = filtered[
                filtered["Course"] == selected_course
            ]

        st.write("Total Records:", len(filtered))

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download CSV",
            filtered.to_csv(index=False),
            file_name="student_records.csv",
            mime="text/csv"
        )

    else:
        st.info("No student records available.")


# UPDATE STUDENT
elif menu == "Update Student":

    st.title("✏️ Update Student Record")

    if len(df) > 0:

        sid = st.selectbox(
            "Select Student ID",
            df["Student ID"].astype(str).tolist()
        )

        student = df[
            df["Student ID"].astype(str) == sid
        ].iloc[0]

        with st.form("update_form"):

            name = st.text_input(
                "Name", value=str(student["Name"])
            )

            course_options = [
                "B.Tech CSE", "B.Tech AIML", "BCA", "MCA", "BBA"
            ]

            course = st.selectbox(
                "Course",
                course_options,
                index=course_options.index(student["Course"])
                if student["Course"] in course_options else 0
            )

            semester = st.selectbox(
                "Semester",
                [1, 2, 3, 4, 5, 6, 7, 8],
                index=int(student["Semester"]) - 1
            )

            marks = []

            for subject in SUBJECTS:
                marks.append(
                    st.number_input(
                        subject,
                        min_value=0,
                        max_value=100,
                        value=int(student[subject])
                    )
                )

            attendance = st.number_input(
                "Attendance (%)",
                min_value=0.0,
                max_value=100.0,
                value=float(student["Attendance"])
            )

            submit = st.form_submit_button("Save Changes")

            if submit:

                if not name.strip():
                    st.error("Name cannot be empty.")

                else:
                    record = create_record(
                        sid, name.strip(), course,
                        semester, marks, attendance
                    )

                    updated = df.copy()

                    index = updated[
                        updated["Student ID"].astype(str) == sid
                    ].index[0]

                    for key, value in record.items():
                        updated.at[index, key] = value

                    st.session_state.students = updated
                    save_data(updated)

                    st.success("Record updated successfully!")
                    st.rerun()

    else:
        st.info("No students available to update.")


# DELETE STUDENT
elif menu == "Delete Student":

    st.title("🗑️ Delete Student Record")

    if len(df) > 0:

        sid = st.selectbox(
            "Select Student ID",
            df["Student ID"].astype(str).tolist()
        )

        student = df[
            df["Student ID"].astype(str) == sid
        ].iloc[0]

        st.write("Student Name:", student["Name"])
        st.write("Course:", student["Course"])

        confirm = st.checkbox("Confirm deletion")

        if st.button("Delete Student", type="primary"):

            if confirm:

                updated = df[
                    df["Student ID"].astype(str) != sid
                ].copy()

                st.session_state.students = updated
                save_data(updated)

                st.success("Student deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm deletion first.")

    else:
        st.info("No student records available.")


# ACADEMIC ANALYTICS
elif menu == "Academic Analytics":

    st.title("📊 Academic Analytics")

    if len(df) > 0:

        st.subheader("Subject-wise Average Marks")

        averages = [
            np.mean(df[subject].astype(float))
            for subject in SUBJECTS
        ]

        fig, ax = plt.subplots()

        ax.bar(SUBJECTS, averages)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Average Marks")
        ax.set_title("Subject Performance")

        plt.xticks(rotation=20)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Grade Distribution")

        grades = df["Grade"].value_counts()

        fig, ax = plt.subplots()

        ax.pie(
            grades.values,
            labels=grades.index,
            autopct="%1.1f%%"
        )

        ax.set_title("Grade Distribution")

        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Top 5 Students")

        top = df.sort_values(
            "Average", ascending=False
        ).head(5)

        st.dataframe(
            top[["Student ID", "Name", "Average", "Grade"]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Add students to view analytics.")
