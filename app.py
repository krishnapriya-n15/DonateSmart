
import streamlit as st
import sqlite3
from ai_assistant import ask_ai

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Donate Smart",
    page_icon="🎁",
    layout="wide"
)

DB_NAME = "data/donate_smart.db"


# -----------------------------
# CUSTOM CSS
# -----------------------------

st.markdown("""
<style>
.stApp {
    background-color: #F5F7FF;
}

[data-testid="stSidebar"] {
    background-color: #171B3D;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #5146C8;
}

.subtitle {
    color: #64748B;
    font-size: 17px;
}

div.stButton > button {
    background: linear-gradient(90deg, #5146C8, #2878D0);
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

div.stButton > button:hover {
    background: #3530A0;
    color: white;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# DATABASE FUNCTIONS
# -----------------------------

def get_connection():
    return sqlite3.connect(DB_NAME)


def get_statistics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM donations")
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM donations
        WHERE status = 'Pending'
    """)
    pending = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM donations
        WHERE status = 'Accepted'
    """)
    accepted = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM donations
        WHERE status = 'Completed'
    """)
    completed = cursor.fetchone()[0]

    conn.close()

    return total, pending, accepted, completed


# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------

st.sidebar.title("🎁 Donate Smart")
st.sidebar.caption("AI-Powered Donation Platform")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "🏠 Home",
        "📦 Donate Items",
        "🏢 Centre Inventory",
        "🤖 AI Assistant",
        "🛠️ Admin Dashboard",
        "📍 Track Donation"
    ]
)

st.sidebar.divider()
st.sidebar.info("SDG 12 - Responsible Consumption")


# -----------------------------
# HOME PAGE
# -----------------------------

if page == "🏠 Home":

    st.markdown(
        '<div class="main-title">DONATE SMART 🎁</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Connecting donors with donation centres that need their items.</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.success(
        "Welcome! Donate useful items and help reduce unnecessary waste."
    )

    total, pending, accepted, completed = get_statistics()

    st.subheader("📊 Platform Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Donations", total)
    col2.metric("Pending", pending)
    col3.metric("Accepted", accepted)
    col4.metric("Completed", completed)

    st.divider()

    st.subheader("🌍 Our Mission")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ♻️ Reduce Waste")
        st.write(
            "Redirect useful items to centres that need them "
            "instead of allowing them to go unused."
        )

    with col2:
        st.markdown("### ❤️ Support Communities")
        st.write(
            "Connect donors and donation centres through "
            "a simple digital platform."
        )

    st.divider()

    st.subheader("✨ Platform Features")

    c1, c2, c3 = st.columns(3)

    c1.info("📦 Smart Donation Matching")
    c2.info("🤖 AI-Powered Assistant")
    c3.info("📍 Donation Tracking")

    st.caption(
        "Sustainable Development Goal 12: "
        "Responsible Consumption and Production."
    )


# -----------------------------
# DONOR PAGE
# -----------------------------

elif page == "📦 Donate Items":

    st.title("📦 Donate an Item")
    st.write("Submit your donation and find a suitable centre.")

    with st.form("donation_form"):

        donor_name = st.text_input("Donor Name")

        item_name = st.selectbox(
            "Select Donation Item",
            ["Books", "Clothes", "Food"]
        )

        quantity = st.number_input(
            "Enter Quantity",
            min_value=1,
            max_value=500,
            value=1
        )

        donor_location = st.text_input("Your Location")

        submitted = st.form_submit_button(
            "🔍 Find Donation Centre"
        )

    if submitted:

        if not donor_name.strip() or not donor_location.strip():

            st.warning("Please enter your name and location.")

        else:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT centres.id,
                       centres.name,
                       centres.location,
                       centres.accepted_items,
                       centres.quantity_limit,
                       centres.storage_capacity,
                       inventory.quantity,
                       inventory.required_quantity
                FROM centres
                JOIN inventory
                ON centres.id = inventory.centre_id
                WHERE LOWER(inventory.item_name) = LOWER(?)
            """, (item_name,))

            centres = cursor.fetchall()

            matches = []

            for centre in centres:

                centre_id = centre[0]
                name = centre[1]
                centre_location = centre[2]
                accepted_items = centre[3] or ""
                quantity_limit = centre[4]
                storage_capacity = centre[5]
                current_quantity = centre[6]
                required_quantity = centre[7]

                cursor.execute("""
                    SELECT COALESCE(SUM(quantity), 0)
                    FROM inventory
                    WHERE centre_id = ?
                """, (centre_id,))

                total_stock = cursor.fetchone()[0]

                accepted_list = [
                    item.strip().lower()
                    for item in accepted_items.split(",")
                ]

                accepts_item = item_name.lower() in accepted_list

                has_capacity = (
                    total_stock + quantity <= storage_capacity
                )

                within_limit = quantity <= quantity_limit

                needs_item = required_quantity > current_quantity

                if (
                    accepts_item
                    and has_capacity
                    and within_limit
                    and needs_item
                ):

                    matches.append({
                        "id": centre_id,
                        "name": name,
                        "location": centre_location,
                        "needed": required_quantity - current_quantity
                    })

            if matches:

                matches.sort(
                    key=lambda centre: centre["needed"],
                    reverse=True
                )

                best = matches[0]

                cursor.execute("""
                    INSERT INTO donations
                    (donor_name, item_name, quantity, centre_id, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    donor_name.strip(),
                    item_name,
                    quantity,
                    best["id"],
                    "Pending"
                ))

                conn.commit()

                st.success("Donation request submitted successfully!")

                st.subheader("⭐ Recommended Donation Centre")

                st.markdown(f"### {best['name']}")
                st.write("Location:", best["location"])
                st.write("Donation Item:", item_name)
                st.write("Quantity:", quantity)

                st.warning("Donation Status: Pending")

            else:

                st.warning(
                    "No suitable centre found. "
                    "Try another item or quantity."
                )

            conn.close()

    st.caption(
        "Note: This prototype matches centres using inventory, "
        "acceptance rules and capacity. Donor location is not yet "
        "used for distance-based matching."
    )


# -----------------------------
# CENTRE INVENTORY PAGE
# -----------------------------

elif page == "🏢 Centre Inventory":

    st.title("🏢 Donation Centre Dashboard")
    st.write("View available stock and item requirements.")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT centres.name,
               centres.location,
               centres.accepted_items,
               inventory.item_name,
               inventory.quantity,
               inventory.required_quantity,
               centres.quantity_limit
        FROM centres
        JOIN inventory
        ON centres.id = inventory.centre_id
        ORDER BY centres.name
    """)

    records = cursor.fetchall()
    conn.close()

    if records:

        centre_names = sorted(set(row[0] for row in records))

        selected_centre = st.selectbox(
            "Choose Donation Centre",
            centre_names
        )

        selected_records = [
            row for row in records
            if row[0] == selected_centre
        ]

        st.subheader(f"📍 {selected_centre}")

        st.write("Location:", selected_records[0][1])
        st.write("Accepted Items:", selected_records[0][2])

        for row in selected_records:

            name, location, accepted, item, quantity, required, limit = row

            with st.container(border=True):

                st.markdown(f"### 📦 {item}")

                col1, col2, col3 = st.columns(3)

                col1.metric("Current Stock", quantity)
                col2.metric("Required Stock", required)
                col3.metric(
                    "Items Needed",
                    max(0, required - quantity)
                )

                st.caption(f"Maximum donation limit: {limit}")

                if quantity < required:
                    st.warning("More items are needed.")
                else:
                    st.success("Stock requirement fulfilled.")

    else:

        st.info("No inventory records found.")


# -----------------------------
# AI CHATBOT PAGE
# -----------------------------

elif page == "🤖 AI Assistant":

    st.title("🤖 Donate Smart AI Assistant")

    st.write(
        "Ask questions about donation centres, "
        "inventory and donation requirements."
    )

    question = st.text_input(
        "Your Question",
        placeholder="Which centre needs more books?"
    )

    if st.button("Ask AI"):

        if question.strip():

            with st.spinner("AI is thinking..."):

                try:

                    answer = ask_ai(question)

                    st.subheader("🤖 AI Response")
                    st.success(answer)

                except Exception as e:

                    st.error(f"AI Error: {e}")

        else:

            st.warning("Please enter a question.")


# -----------------------------
# ADMIN DASHBOARD
# -----------------------------

elif page == "🛠️ Admin Dashboard":

    st.title("🛠️ Admin Dashboard")

    total, pending, accepted, completed = get_statistics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Donations", total)
    col2.metric("Pending", pending)
    col3.metric("Accepted", accepted)
    col4.metric("Completed", completed)

    st.divider()

    st.subheader("📋 All Donation Requests")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT donations.id,
               donations.donor_name,
               donations.item_name,
               donations.quantity,
               centres.name,
               donations.status
        FROM donations
        LEFT JOIN centres
        ON donations.centre_id = centres.id
        ORDER BY donations.id DESC
    """)

    donations = cursor.fetchall()
    conn.close()

    if donations:

        for donation in donations:

            donation_id, donor, item, quantity, centre, status = donation

            with st.expander(
                f"Donation #{donation_id} - {donor}"
            ):

                st.write("Item:", item)
                st.write("Quantity:", quantity)
                st.write("Centre:", centre)
                st.write("Current Status:", status)

                status_options = [
                    "Pending",
                    "Accepted",
                    "Completed"
                ]

                current_index = (
                    status_options.index(status)
                    if status in status_options
                    else 0
                )

                new_status = st.selectbox(
                    "Update Donation Status",
                    status_options,
                    index=current_index,
                    key=f"status_{donation_id}"
                )

                if st.button(
                    "Save Status",
                    key=f"update_{donation_id}"
                ):

                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        UPDATE donations
                        SET status = ?
                        WHERE id = ?
                    """, (new_status, donation_id))

                    conn.commit()
                    conn.close()

                    st.success("Donation status updated!")
                    st.rerun()

    else:

        st.info("No donation requests available yet.")


# -----------------------------
# TRACK DONATION PAGE
# -----------------------------

elif page == "📍 Track Donation":

    st.title("📍 Track Your Donation")

    st.write("Check the current status of your donation request.")

    donor_search = st.text_input(
        "Enter your donor name"
    )

    if st.button("Track Donation"):

        if donor_search.strip():

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT donations.id,
                       donations.item_name,
                       donations.quantity,
                       centres.name,
                       donations.status
                FROM donations
                LEFT JOIN centres
                ON donations.centre_id = centres.id
                WHERE LOWER(donations.donor_name) = LOWER(?)
                ORDER BY donations.id DESC
            """, (donor_search.strip(),))

            results = cursor.fetchall()
            conn.close()

            if results:

                for result in results:

                    donation_id, item, quantity, centre, status = result

                    with st.container(border=True):

                        st.subheader(f"Donation #{donation_id}")

                        st.write("Item:", item)
                        st.write("Quantity:", quantity)
                        st.write("Donation Centre:", centre)

                        if status == "Pending":

                            st.warning("⏳ Donation is Pending")

                        elif status == "Accepted":

                            st.info("📦 Donation has been Accepted")

                        elif status == "Completed":

                            st.success("✅ Donation is Completed")

                        else:

                            st.write("Status:", status)

            else:

                st.error("No donation records found.")

        else:

            st.warning("Please enter your donor name.")


# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.markdown(
    "<center>🎁 Donate Smart | AI-Powered Donation Management "
    "| SDG 12 - Responsible Consumption</center>",
    unsafe_allow_html=True
)

