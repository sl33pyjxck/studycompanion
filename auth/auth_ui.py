import streamlit as st
from auth.database import (
    create_user, find_user_by_username, find_user_by_email,
    find_user_by_username_or_email, update_last_login,
    admin_exists, set_user_admin
)
from auth.hash import hash_password, verify_password

def render_login_page():
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0 0.5rem 0;">
            <h1 style="font-size: 3rem; background: linear-gradient(to right, #6366f1, #a855f7);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                Study Companion 🎓
            </h1>
            <p style="font-size: 1.1rem; color: #94a3b8;">Learn Smarter with AI-Powered Notes</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container():
            st.markdown(
                "<div class='study-card'><h3 style='margin-top:0; text-align:center;'>Welcome Back</h3>",
                unsafe_allow_html=True
            )

            tab_login, tab_register = st.tabs(["Sign In", "Create Account"])

            with tab_login:
                with st.form("login_form"):
                    login_input = st.text_input("Username or Email", placeholder="Enter your username or email")
                    login_password = st.text_input("Password", type="password", placeholder="Enter your password")
                    submitted = st.form_submit_button("Sign In", width='stretch')
                    if submitted:
                        if not login_input or not login_password:
                            st.error("Please fill in all fields.")
                        else:
                            user = find_user_by_username_or_email(login_input)
                            if user and verify_password(login_password, user["password_hash"]):
                                update_last_login(user["id"])
                                st.session_state["authenticated"] = True
                                st.session_state["user"] = {
                                    "id": user["id"],
                                    "username": user["username"],
                                    "email": user["email"],
                                    "is_admin": user["is_admin"],
                                    "created_at": user["created_at"],
                                    "last_login": user["last_login"]
                                }
                                st.rerun()
                            else:
                                st.error("Invalid credentials. Please try again.")

            with tab_register:
                with st.form("register_form"):
                    reg_username = st.text_input("Username", placeholder="Choose a username")
                    reg_email = st.text_input("Email", placeholder="Enter your email address")
                    reg_password = st.text_input("Password", type="password", placeholder="Create a password")
                    reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
                    submitted_reg = st.form_submit_button("Create Account", width='stretch')
                    if submitted_reg:
                        if not reg_username or not reg_email or not reg_password or not reg_confirm:
                            st.error("Please fill in all fields.")
                        elif reg_password != reg_confirm:
                            st.error("Passwords do not match.")
                        elif len(reg_password) < 6:
                            st.error("Password must be at least 6 characters.")
                        elif find_user_by_username(reg_username):
                            st.error("Username is already taken. Please choose another.")
                        elif find_user_by_email(reg_email):
                            st.error("An account with this email already exists.")
                        else:
                            password_hash = hash_password(reg_password)
                            user_id = create_user(reg_username, reg_email, password_hash)
                            if not admin_exists():
                                set_user_admin(user_id)
                            st.success("Account created successfully! You can now sign in.")

            st.markdown("</div>", unsafe_allow_html=True)
