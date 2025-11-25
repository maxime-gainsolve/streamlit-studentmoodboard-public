import streamlit as st
from supa import supabase

def auth_block():
    """Show login/sign-up UI. Return profile dict when logged in, else None."""
    sess = st.session_state.get("supabase_session")
    if sess:
        user = sess.user
        
        # Try to get display name from user metadata first, then from profiles table
        display_name = user.user_metadata.get('display_name')
        
        if not display_name:
            try:
                prof = (
                    supabase.table("profiles")
                    .select("*")
                    .eq("id", user.id)
                    .single()
                    .execute()
                ).data
                display_name = prof.get('display_name')
            except:
                prof = None
        
        # Fallback to email prefix if no display name is found
        if not display_name:
            display_name = user.email.split('@')[0] if user.email else "User"
        
        col1, col2, col3 = st.columns([2,1,1])
        with col1:
            st.write(f"Signed in as **{display_name}**")
        with col2:
            if st.button("Update Name"):
                st.session_state["show_name_update"] = True
        with col3:
            if st.button("Sign out"):
                st.session_state.pop("supabase_session", None)
                st.rerun()
        
        # Show name update form if requested
        if st.session_state.get("show_name_update"):
            new_name = st.text_input("New display name", value=display_name, key="update_name")
            col_update1, col_update2 = st.columns([1,1])
            with col_update1:
                if st.button("Save"):
                    try:
                        # Update user metadata
                        updated_user = supabase.auth.update_user({"data": {"display_name": new_name}})
                        # Update the session with the new user data
                        if updated_user.user:
                            # Create a new session object with the updated user
                            current_session = st.session_state["supabase_session"]
                            current_session.user = updated_user.user
                            st.session_state["supabase_session"] = current_session
                        st.success("Display name updated!")
                        st.session_state["show_name_update"] = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"Update failed: {e}")
            with col_update2:
                if st.button("Cancel"):
                    st.session_state["show_name_update"] = False
                    st.rerun()
        
        # Return a profile dict with the display name
        return {
            "id": user.id,
            "display_name": display_name,
            "email": user.email
        }

    tabs = st.tabs(["Sign in", "Sign up"])
    with tabs[0]:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pwd")
        if st.button("Login"):
            try:
                res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state["supabase_session"] = res.session
                st.rerun()
            except Exception as e:
                st.error(f"Login failed: {e}")
    with tabs[1]:
        email = st.text_input("Email ", key="reg_email")
        password = st.text_input("Password ", type="password", key="reg_pwd")
        display_name = st.text_input("Display name", key="reg_dn")
        if st.button("Create account"):
            try:
                res = supabase.auth.sign_up({"email": email, "password": password, "options": {"data": {"display_name": display_name}}})
                st.success("Check your inbox to verify your email, then log in.")
            except Exception as e:
                st.error(f"Sign-up failed: {e}")
    return None
