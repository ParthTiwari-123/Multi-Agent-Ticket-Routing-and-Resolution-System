
import streamlit as st
import requests
from collections import Counter

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Multi-Agent Ticket System",
    page_icon="🎫",
    layout="wide"
)

st.title("🎫 Multi-Agent Ticket Routing System")

st.markdown(
    "AI-powered customer support ticket management dashboard"
)

st.divider()

# Preserve selected ticket across Streamlit reruns
if "selected_ticket" not in st.session_state:
    st.session_state.selected_ticket = None


# Sidebar Navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Create Ticket",
        "Manage Tickets"
    ]
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.header("Dashboard")
    st.write("Live overview of customer support tickets.")

    try:
        response = requests.get(
            f"{API_URL}/tickets",
            params={"limit": 100},
            timeout=15
        )

        response.raise_for_status()

        data = response.json()
        tickets = data["tickets"]

        total = data["total"]

        approved = sum(
            1 for ticket in tickets
            if ticket["status"] == "APPROVED"
        )

        rejected = sum(
            1 for ticket in tickets
            if ticket["status"] == "REJECTED"
        )

        failed = sum(
            1 for ticket in tickets
            if ticket["status"] == "FAILED"
        )

        status_counts = Counter(
            ticket["status"] for ticket in tickets
        )
        priority_counts = Counter(
            ticket["priority"]
            for ticket in tickets
            if ticket["priority"]
        )

        st.subheader("Ticket Priority Distribution")

        st.bar_chart(
            dict(priority_counts),
            x_label="Priority",
            y_label="Number of Tickets"
        )

        st.divider()

        st.subheader("Ticket Status Distribution")

        st.bar_chart(
            dict(status_counts),
            x_label="Status",
            y_label="Number of Tickets"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Tickets", total)
        col2.metric("Approved", approved)
        col3.metric("Rejected", rejected)
        col4.metric("Failed", failed)

        st.divider()

        st.subheader("Recent Tickets")

        st.dataframe(
            [
                {
                    "Ticket ID": ticket["ticket_id"],
                    "Customer ID": ticket["customer_id"],
                    "Category": ticket["category"],
                    "Priority": ticket["priority"],
                    "Department": ticket["assigned_department"],
                    "Status": ticket["status"]
                }
                for ticket in tickets
            ],
            use_container_width=True,
            hide_index=True
        )

    except requests.exceptions.RequestException:
        st.error(
            "Unable to fetch ticket data. "
            "Check your FastAPI server."
        )


# ==========================================
# CREATE TICKET
# ==========================================

elif page == "Create Ticket":

    st.header("Create New Ticket")

    st.write("Submit a customer support request.")

    with st.form("create_ticket_form"):

        customer_id = st.number_input(
            "Customer ID",
            min_value=1,
            step=1
        )

        message = st.text_area(
            "Customer Message",
            placeholder="Describe your issue...",
            max_chars=2000
        )

        submitted = st.form_submit_button(
            "Submit Ticket"
        )

    if submitted:

        if len(message.strip()) < 5:
            st.error(
                "Message must contain at least 5 characters."
            )

        else:

            payload = {
                "customer_id": customer_id,
                "message": message
            }

            try:
                response = requests.post(
                    f"{API_URL}/tickets",
                    json=payload,
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()

                st.success("Ticket created successfully!")

                st.subheader("Ticket Details")
                st.json(result)

            except requests.exceptions.HTTPError:
                st.error(
                    f"API Error ({response.status_code}): "
                    f"{response.text}"
                )

            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to FastAPI. "
                    "Make sure the backend server is running."
                )

            except requests.exceptions.Timeout:
                st.error(
                    "Request timed out. Please try again."
                )


# ==========================================
# MANAGE TICKETS
# ==========================================

elif page == "Manage Tickets":

    st.header("Manage Tickets")
    if st.session_state.get("ticket_deleted", False):
        st.success("Ticket deleted successfully!")
        st.session_state.ticket_deleted = False
    # --------------------------------------
    # SEARCH TICKET BY ID
    # --------------------------------------

    st.subheader("Search Ticket by ID")

    ticket_id = st.number_input(
        "Enter Ticket ID",
        min_value=1,
        step=1
    )

    if st.button("Search Ticket"):

        st.session_state.selected_ticket = None

        try:
            response = requests.get(
                f"{API_URL}/tickets/{int(ticket_id)}",
                timeout=15
            )

            if response.status_code == 404:
                st.warning("Ticket not found.")

            else:
                response.raise_for_status()

                st.session_state.selected_ticket = response.json()

        except requests.exceptions.RequestException:
            st.error("Unable to connect to the backend.")

    # --------------------------------------
    # DISPLAY SELECTED TICKET
    # --------------------------------------

    ticket = st.session_state.selected_ticket

    if ticket is not None:

        st.success("Ticket found!")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Ticket ID",
            ticket["ticket_id"]
        )

        col2.metric(
            "Customer ID",
            ticket["customer_id"]
        )

        col3.metric(
            "Retry Count",
            ticket["retry_count"]
        )

        st.write("**Message:**", ticket["message"])
        st.write("**Category:**", ticket["category"] or "N/A")
        st.write("**Priority:**", ticket["priority"] or "N/A")
        st.write(
            "**Department:**",
            ticket["assigned_department"] or "N/A"
        )
        st.write("**Status:**", ticket["status"])

        st.divider()

        st.subheader("Resolution")

        st.write(
            ticket["resolution"]
            or "No resolution available."
        )

        st.subheader("Validation Feedback")

        st.write(
            ticket["validation_feedback"]
            or "No validation feedback available."
        )

        # ----------------------------------
        # UPDATE TICKET STATUS
        # ----------------------------------

        st.divider()

        st.subheader("Update Ticket Status")

        new_status = st.selectbox(
            "Select New Status",
            [
                "OPEN",
                "PROCESSING",
                "APPROVED",
                "REJECTED",
                "FAILED",
                "CLOSED"
            ],
            index=(
                [
                    "OPEN",
                    "PROCESSING",
                    "APPROVED",
                    "REJECTED",
                    "FAILED",
                    "CLOSED"
                ].index(ticket["status"])
                if ticket["status"] in [
                    "OPEN",
                    "PROCESSING",
                    "APPROVED",
                    "REJECTED",
                    "FAILED",
                    "CLOSED"
                ]
                else 0
            )
        )

        if st.button("Update Status"):

            try:
                response = requests.patch(
                    f"{API_URL}/tickets/{ticket['ticket_id']}/status",
                    json={"status": new_status},
                    timeout=15
                )

                response.raise_for_status()

                # Fetch the updated ticket
                updated_response = requests.get(
                    f"{API_URL}/tickets/{ticket['ticket_id']}",
                    timeout=15
                )

                updated_response.raise_for_status()

                st.session_state.selected_ticket = (
                    updated_response.json()
                )

                st.success(
                    "Ticket status updated successfully!"
                )

                st.rerun()

            except requests.exceptions.HTTPError:
                st.error(
                    f"Update failed: {response.text}"
                )

            except requests.exceptions.RequestException:
                st.error(
                    "Unable to connect to the backend."
                )
        # ----------------------------------
        # DELETE TICKET
        # ----------------------------------

        st.divider()

        st.subheader("Delete Ticket")

        confirm_delete = st.checkbox(
            f"I confirm that I want to delete ticket {ticket['ticket_id']}"
        )

        if st.button(
            "Delete Ticket",
            type="primary",
            disabled=not confirm_delete
        ):
            try:
                response = requests.delete(
                    f"{API_URL}/tickets/{ticket['ticket_id']}",
                    timeout=15
                )

                response.raise_for_status()

                st.session_state.selected_ticket = None
                st.session_state.ticket_deleted = True

                st.rerun()

            except requests.exceptions.HTTPError:
                st.error(f"Delete failed: {response.text}")

            except requests.exceptions.RequestException:
                st.error("Unable to connect to the backend.")
    # --------------------------------------
    # FILTER TICKETS
    # --------------------------------------

    st.divider()

    st.subheader("All Tickets")

    try:

        col1, col2, col3 = st.columns(3)

        with col1:
            priority_filter = st.selectbox(
                "Filter by Priority",
                [
                    "ALL",
                    "CRITICAL",
                    "HIGH",
                    "MEDIUM",
                    "LOW"
                ]
            )

        with col2:
            category_filter = st.selectbox(
                "Filter by Category",
                [
                    "ALL",
                    "AUTHENTICATION",
                    "BILLING",
                    "SHIPPING",
                    "TECHNICAL",
                    "GENERAL"
                ]
            )

        with col3:
            status_filter = st.selectbox(
                "Filter by Status",
                [
                    "ALL",
                    "OPEN",
                    "PROCESSING",
                    "APPROVED",
                    "REJECTED",
                    "FAILED",
                    "CLOSED"
                ]
            )

        params = {"limit": 100}

        if priority_filter != "ALL":
            params["priority"] = priority_filter

        if category_filter != "ALL":
            params["category"] = category_filter

        if status_filter != "ALL":
            params["status"] = status_filter

        response = requests.get(
            f"{API_URL}/tickets",
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()
        tickets = data["tickets"]

        st.write(
            f"Matching Tickets: {data['total']}"
        )

        if tickets:

            st.dataframe(
                [
                    {
                        "Ticket ID": ticket["ticket_id"],
                        "Customer ID": ticket["customer_id"],
                        "Message": ticket["message"],
                        "Category": ticket["category"],
                        "Priority": ticket["priority"],
                        "Department": ticket["assigned_department"],
                        "Status": ticket["status"]
                    }
                    for ticket in tickets
                ],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No tickets found.")

    except requests.exceptions.RequestException:
        st.error(
            "Unable to fetch tickets. "
            "Check your FastAPI server."
        )