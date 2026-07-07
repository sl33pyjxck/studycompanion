import streamlit as st
import pandas as pd
from auth.database import get_all_users, get_login_history

def render_admin_dashboard():
    user = st.session_state["user"]
    if not user.get("is_admin"):
        st.error("Access denied. Admin privileges required.")
        return

    st.markdown(
        """
        <div style="text-align: center; padding: 1rem 0 0.5rem 0;">
            <h1 style="font-size: 2.5rem; background: linear-gradient(to right, #6366f1, #a855f7);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                Admin Dashboard
            </h1>
            <p style="font-size: 1rem; color: #94a3b8;">Manage registered users</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    search_query = st.text_input("🔍 Search users by username or email", placeholder="Type to search...")

    col1, col2 = st.columns(2)
    with col1:
        sort_by = st.selectbox("Sort by", options=["username", "email", "created_at", "last_login"], index=0)
    with col2:
        sort_order = st.selectbox("Order", options=["asc", "desc"], index=0)

    users = get_all_users(search=search_query, sort_by=sort_by, sort_order=sort_order)

    if not users:
        st.info("No users found.")
        return

    df = pd.DataFrame(users)
    df.columns = ["ID", "Username", "Email", "Admin", "Created At", "Last Login"]
    df["Admin"] = df["Admin"].apply(lambda x: "✅" if x else "—")

    st.dataframe(df, width='stretch', hide_index=True)

    st.markdown("---")
    st.markdown("### 📜 Login History")

    user_ids_for_history = [u["id"] for u in users]
    if user_ids_for_history:
        selected_user = st.selectbox(
            "Select user to view login history",
            options=user_ids_for_history,
            format_func=lambda uid: next(
                (f"{u['username']} ({u['email']})" for u in users if u["id"] == uid), str(uid)
            )
        )
        history = get_login_history(selected_user)
        if history:
            history_df = pd.DataFrame(history)
            history_df.columns = ["ID", "Login Time"]
            st.dataframe(history_df, width='stretch', hide_index=True)
        else:
            st.info("No login history for this user.")
