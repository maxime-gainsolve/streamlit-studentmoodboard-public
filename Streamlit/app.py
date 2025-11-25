import os, time, math
from dotenv import load_dotenv
import streamlit as st
from streamlit_option_menu import option_menu
from auth_ui import auth_block
from supa import supabase

# Load environment variables from .venv file
load_dotenv(".venv")

# Alternative method: manually read the .venv file if load_dotenv fails
if not os.getenv("OPENAI_API_KEY"):
    try:
        with open(".venv", "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    os.environ["OPENAI_API_KEY"] = api_key
                    break
    except FileNotFoundError:
        pass
    except Exception as e:
        pass

# If you use OpenAI in other modules, they'll read OPENAI_API_KEY from env


st.set_page_config(page_title="Student Psychologist GPT", page_icon="🧠", layout="wide")
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# --- Authentication ---
profile = auth_block()
uid = None if profile is None else profile["id"]
display_name = (profile or {}).get("display_name") or "student"


# --- Session: get/display user's name (fallback for non-authenticated users) ---
if "student_name" not in st.session_state:
    st.session_state.student_name = display_name

with st.sidebar:
    st.markdown("### 👋 Profile")
    if profile:
        st.markdown(f"**Signed in as:** {display_name}")
    else:
        st.session_state.student_name = st.text_input("Your name", value=st.session_state.student_name)
        st.caption("Your name personalizes the prompts across pages.")

# --- Top Navbar ---
with st.container():
    chosen = option_menu(
        None,
        ["🏠 Home", "📓 Diary", "📚 Study room", "💨 Relaxing room", "💪 Gym", "📊 Mood history", "🪨 RPS Lab"],
        icons=None,
        menu_icon="cast",
        default_index=0,
        orientation="horizontal",
        styles={
            "container": {"padding": "0!important", "background-color": "#F5F0FF"},
            "nav": {"background-color": "#F5F0FF"},
            "icon": {"color": "#6C63FF"},
            "nav-link": {"font-size": "16px", "margin":"0 8px", "padding":"6px 12px", "border-radius":"10px", "color": "#2D3436"},
            "nav-link-selected": {"background-color": "#6C63FF", "color":"#FFFFFF"},
            "nav-link:hover": {"background-color": "#918BFF", "color":"#FFFFFF"},
        }
    )

# --- Centered site title shown on every page ---
st.markdown('<div class="main-title">🧠 Student Psychologist GPT</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subtitle">Welcome back, {display_name}! We are here to support your well-being and study flow.</div>', unsafe_allow_html=True)

name = display_name.strip() or "student"

# ---------- HOME ----------
if chosen == "🏠 Home":
    st.markdown("<div class='page-intro'>🏠 Home</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Explore your mood and pick today's dinosaur vibe.</div>", unsafe_allow_html=True)

    dino = st.text_input(f"🦕 Hey {name}! What kind of dinosaur are you feeling today?", placeholder="ankylosaurus, velociraptor, ...")

    if dino.strip():
        # Use local images from Dinosaur folder
        img_map = {
            "t-rex": "Dinosaur/T-rex.jpeg",
            "triceratops": "Dinosaur/triceratops.jpeg", 
            "stegosaurus": "Dinosaur/stegosaurus.jpeg",
            "velociraptor": "Dinosaur/velociraptor.jpeg",
            "brontosaurus": "Dinosaur/brontosaurus.webp",
            "pterodactyl": "Dinosaur/pterodactyl.jpeg",
            "diplodocus": "Dinosaur/diplodocus.jpg",
            "allosaurus": "Dinosaur/allosaurus.jpg",
            "spinosaurus": "Dinosaur/spinosaurus.avif",
            "ankylosaurus": "Dinosaur/ankylosaurus.jpeg"
        }
        
        # Check for exact matches first, then partial matches
        key = dino.lower().replace(" ", "").replace("-", "")
        image_path = None
        
        # Try exact match first
        if key in img_map:
            image_path = img_map[key]
        else:
            # Try partial matches
            for dino_name, path in img_map.items():
                if dino_name in key or key in dino_name:
                    image_path = path
                    break
        
        # Create the dinosaur card HTML structure
        dino_name = dino.strip()
        dino_image_html = ""
        
        if image_path:
            try:
                # Use base64 encoding for the image to embed it directly
                import base64
                with open(image_path, "rb") as img_file:
                    img_data = base64.b64encode(img_file.read()).decode()
                    # Determine the correct MIME type based on file extension
                    if image_path.endswith('.webp'):
                        mime_type = 'image/webp'
                    elif image_path.endswith('.avif'):
                        mime_type = 'image/avif'
                    elif image_path.endswith('.jpg') or image_path.endswith('.jpeg'):
                        mime_type = 'image/jpeg'
                    else:
                        mime_type = 'image/jpeg'  # default
                    dino_image_html = f'<img src="data:{mime_type};base64,{img_data}" style="width: 100%; max-width: 400px; height: auto; border-radius: 12px; margin: 20px 0;">'
            except Exception as e:
                # Fallback to a default dinosaur image if the specific one fails
                try:
                    import base64
                    with open("Dinosaur/T-rex.jpeg", "rb") as img_file:
                        img_data = base64.b64encode(img_file.read()).decode()
                        dino_image_html = f'<img src="data:image/jpeg;base64,{img_data}" style="width: 100%; max-width: 400px; height: auto; border-radius: 12px; margin: 20px 0;">'
                except:
                    dino_image_html = '<div style="font-size: 4rem; margin: 2rem 0;">🦕</div>'
        else:
            # Use a default dinosaur image when no specific match is found
            try:
                import base64
                with open("Dinosaur/T-rex.jpeg", "rb") as img_file:
                    img_data = base64.b64encode(img_file.read()).decode()
                    dino_image_html = f'<img src="data:image/jpeg;base64,{img_data}" style="width: 100%; max-width: 400px; height: auto; border-radius: 12px; margin: 20px 0;">'
            except:
                dino_image_html = '<div style="font-size: 4rem; margin: 2rem 0;">🦕</div>'
        
        # Create the complete card HTML
        card_html = f"""
        <div class="dinosaur-card">
            <div class="dinosaur-name">{dino_name}</div>
            <div class="dinosaur-image-container">
                {dino_image_html}
            </div>
            <div class="dinosaur-choice">YOUR CHOICE</div>
        </div>
        """
        
        st.markdown(card_html, unsafe_allow_html=True)

# ---------- DIARY ----------
elif chosen == "📓 Diary":
    from ai_utils import extract_keywords, analyze_entry, AIError
    st.markdown(f"<div class='page-intro'>📓 {display_name}'s Diary</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Express yourself freely – this is your safe space.</div>", unsafe_allow_html=True)

    if uid:
        mood = st.slider("Mood (0–10)", 0, 10, 5)
        text = st.text_area("How are you feeling today? Share your thoughts…", height=160)
        colA, colB = st.columns([1,1])
        with colA:
            save_clicked = st.button("📝 Save entry", type="primary")
        with colB:
            analyze_clicked = st.button("✨ Get analysis")

        # Fetch recent history (for display + analysis context)
        try:
            history_rows = (
                supabase
                .table("diary_entries")
                .select("*")
                .order("created_at", desc=True)
                .limit(10)
                .execute()
                .data
            )
        except Exception as e:
            st.warning(f"Could not load recent diary history (database unreachable): {e}")
            history_rows = []

        if save_clicked and text.strip():
            try:
                with st.spinner("Extracting keywords…"):
                    kws = extract_keywords(text, max_k=8)
                res = supabase.table("diary_entries").insert({
                    "content": text,
                    "mood": mood,
                    "keywords": kws
                }).execute()
                st.success(f"Saved ✔ (keywords: {', '.join(kws) if kws else 'none'})")
            except AIError as e:
                st.warning(f"Saved without keywords (AI error): {e}")
                supabase.table("diary_entries").insert({"content": text, "mood": mood}).execute()
            except Exception as e:
                st.error(f"Save failed: {e}")

        if analyze_clicked and text.strip():
            try:
                with st.spinner("Analyzing your note with context…"):
                    analysis = analyze_entry(text, history_rows)
                st.subheader("Your analysis")
                st.write(analysis.get("summary", ""))
                st.metric("Estimated mood", analysis.get("mood_estimate", 5))
                adv = analysis.get("advice", [])
                if adv:
                    st.markdown("**Warm advice**")
                    for a in adv:
                        st.write("• ", a)
                # Option to persist this analysis onto the most recent matching text (or as a new row update)
                if st.checkbox("Save this analysis to the latest entry", value=True):
                    try:
                        # get latest entry by this user that matches current text (or just latest row)
                        latest = history_rows[0] if history_rows else None
                        if latest and latest.get("content") == text:
                            supabase.table("diary_entries").update({"analysis": analysis, "advice": "\n".join(adv) if adv else None}).eq("id", latest["id"]).execute()
                        else:
                            # create a new row with analysis attached if not already saved
                            supabase.table("diary_entries").insert({
                                "content": text,
                                "mood": mood,
                                "analysis": analysis,
                                "advice": "\n".join(adv) if adv else None
                            }).execute()
                        st.success("Analysis saved.")
                    except Exception as e:
                        st.warning(f"Could not save analysis: {e}")
            except AIError as e:
                st.error(f"Analysis failed: {e}")

        # List recent entries
        rows = supabase.table("diary_entries").select("*").order("created_at", desc=True).limit(20).execute().data
        if rows:
            st.divider()
            for r in rows:
                st.markdown(f"**{r['created_at']}** — {r['content']} _(mood {r.get('mood','-')})_")
                if r.get("keywords"):
                    st.caption("keywords: " + ", ".join(r["keywords"]))
                if r.get("advice"):
                    with st.expander("Show analysis & advice"):
                        if r.get("analysis"):
                            st.write(r["analysis"].get("summary", ""))
                            st.metric("Estimated mood", r["analysis"].get("mood_estimate", 5))
                        st.write(r.get("advice"))
    else:
        st.info("Sign in to save and analyze your diary entries.")


# ---------- MOOD HISTORY ----------
elif chosen == "📊 Mood history":
    import pandas as pd, numpy as np
    import plotly.graph_objects as go
    from datetime import date as _date, timedelta as _timedelta

    st.markdown("<div class='page-intro'>📈 Mood history 2025</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>A calendar view of your recorded mood in 2025. Darker green = higher mood, red = lower mood.</div>", unsafe_allow_html=True)

    if not uid:
        st.info("Sign in to view your mood history.")
    else:
        try:
            # Fetch 2025 entries (RLS ensures only current user's rows)
            start_yr = "2025-01-01T00:00:00Z"
            end_yr = "2026-01-01T00:00:00Z"
            rows = (
                supabase
                .table("diary_entries")
                .select("created_at,mood")
                .gte("created_at", start_yr)
                .lt("created_at", end_yr)
                .order("created_at", desc=False)
                .execute()
                .data
            ) or []

            if len(rows) == 0:
                st.info("No mood entries found for 2025 yet.")

            df = pd.DataFrame(rows)
            if not df.empty and "created_at" in df.columns:
                df["created_at"] = pd.to_datetime(df["created_at"], utc=True).dt.tz_convert(None)
                df["date"] = df["created_at"].dt.date
                day_mood = df.groupby("date")["mood"].mean().clip(lower=0, upper=10)
            else:
                day_mood = pd.Series(dtype=float)

            year = 2025
            y_start = _date(year, 1, 1)
            y_end = _date(year, 12, 31)

            # Grid spans full weeks covering the year (Mon-Sun)
            start_monday = y_start - _timedelta(days=y_start.weekday())
            end_sunday = y_end + _timedelta(days=(6 - y_end.weekday()))
            num_days = (end_sunday - start_monday).days + 1
            all_dates = [start_monday + _timedelta(days=i) for i in range(num_days)]

            grid = pd.DataFrame({"date": all_dates})
            grid["in_year"] = grid["date"].apply(lambda d: y_start <= d <= y_end)
            grid["date_ts"] = pd.to_datetime(grid["date"])
            grid["weekday"] = grid["date_ts"].dt.weekday  # 0=Mon
            grid["week"] = ((grid["date_ts"] - pd.to_datetime(start_monday)).dt.days // 7)

            mood_map = day_mood.to_dict()
            grid["mood"] = grid["date"].apply(lambda d: mood_map.get(d) if (y_start <= d <= y_end) else None)

            weeks = int(grid["week"].max()) + 1 if not grid.empty else 0
            z = [[None] * weeks for _ in range(7)]
            for _, r in grid.iterrows():
                w = int(r["week"])
                wd = int(r["weekday"])
                z[wd][w] = r["mood"] if r["in_year"] else None

            y_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            month_starts = [_date(year, m, 1) for m in range(1, 13)]
            month_weeks = [int(((pd.to_datetime(ms) - pd.to_datetime(start_monday)).days // 7)) for ms in month_starts]
            month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

            fig = go.Figure(
                data=go.Heatmap(
                    z=z,
                    x=list(range(weeks)),
                    y=y_labels,
                    colorscale="RdYlGn",
                    zmin=0,
                    zmax=10,
                    colorbar=dict(title="Mood (0–10)")
                )
            )
            fig.update_layout(
                xaxis=dict(tickmode="array", tickvals=month_weeks, ticktext=month_names, showgrid=False, zeroline=False),
                yaxis=dict(autorange="reversed", showgrid=False, zeroline=False),
                margin=dict(l=10, r=10, t=10, b=10),
                height=260
            )

            st.plotly_chart(fig, use_container_width=True)
            st.caption("Days without entries are blank. Based on your private diary entries.")
        except Exception as e:
            st.error(f"Failed to render mood history: {e}")

# ---------- STUDY ROOM (POMODORO) ----------
elif chosen == "📚 Study room":
    st.markdown("<div class='page-intro'>📚 Study room</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Focus with a Pomodoro timer. Stay hydrated and take short breaks.</div>", unsafe_allow_html=True)

    st.video("https://www.youtube.com/watch?v=MkQRthMl_sM")

    work_min = st.number_input("Work minutes", 1, 90, 25)
    break_min = st.number_input("Break minutes", 1, 30, 5)
    num_sessions = st.number_input("Number of sessions", 1, 10, 1)

    # Initialize session state
    if "pomo_state" not in st.session_state:
        st.session_state.pomo_state = "idle"  # idle | work | break
        st.session_state.ends_at = 0
        st.session_state.current_session = 0
        st.session_state.total_sessions = 1

    colA, colB, colC = st.columns(3)
    with colA:
        if st.button("▶️ Start Work"):
            st.session_state.pomo_state = "work"
            st.session_state.ends_at = time.time() + work_min*60
            st.session_state.current_session = 1
            st.session_state.total_sessions = num_sessions
    with colB:
        if st.button("☕ Start Break"):
            st.session_state.pomo_state = "break"
            st.session_state.ends_at = time.time() + break_min*60
    with colC:
        if st.button("⏹️ Reset"):
            st.session_state.pomo_state = "idle"
            st.session_state.ends_at = 0
            st.session_state.current_session = 0
            st.session_state.total_sessions = 1

    if st.session_state.pomo_state != "idle":
        remaining = max(0, int(st.session_state.ends_at - time.time()))
        mins, secs = divmod(remaining, 60)
        phase = "Work" if st.session_state.pomo_state == "work" else "Break"
        current_session = st.session_state.current_session
        total_sessions = st.session_state.total_sessions
        
        # Display session info and timer with darker font color
        session_info = f"Session {current_session}/{total_sessions}"
        st.markdown(f'<div style="font-size: 1.2rem; font-weight: 600; color: #1a1a1a !important; text-align: center; margin: 0.5rem 0;">{session_info}</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="font-size: 2.5rem; font-weight: 700; color: #1a1a1a !important; text-align: center; margin: 1rem 0;">{phase} ⏳ {mins:02d}:{secs:02d}</div>', unsafe_allow_html=True)
        
        total_time = work_min*60 if st.session_state.pomo_state == "work" else break_min*60
        progress_value = max(0, min(1, 1 - remaining / total_time))
        st.progress(progress_value)
        
        # Auto-refresh the page every second while timer is running
        if remaining > 0:
            time.sleep(1)
            st.rerun()
        else:
            # Timer finished - handle automatic transitions
            if st.session_state.pomo_state == "work":
                # Work session ended - switch to break
                if current_session <= total_sessions:
                    st.session_state.pomo_state = "break"
                    st.session_state.ends_at = time.time() + break_min*60
                    st.success(f"Work session {current_session} completed! Starting break... ☕")
                    st.rerun()
            elif st.session_state.pomo_state == "break":
                # Break ended - check if more sessions remain
                if current_session < total_sessions:
                    # More sessions to go - start next work session
                    st.session_state.pomo_state = "work"
                    st.session_state.current_session = current_session + 1
                    st.session_state.ends_at = time.time() + work_min*60
                    st.success(f"Break completed! Starting work session {st.session_state.current_session}... ▶️")
                    st.rerun()
                else:
                    # All sessions completed
                    st.session_state.pomo_state = "idle"
                    st.session_state.ends_at = 0
                    st.session_state.current_session = 0
                    st.success(f"🎉 All {total_sessions} session(s) completed! Great work! 🎉")
                    st.rerun()

# ---------- RELAXING ROOM (MEDITATION) ----------
elif chosen == "💨 Relaxing room":
    st.markdown("<div class='page-intro'>🧘 Relaxing room</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Take a breath. A few mindful minutes can reset your day.</div>", unsafe_allow_html=True)

    # Existing soothing video
    st.video("https://www.youtube.com/watch?v=inpok4MKVLM")

    st.markdown("**Quick tips**")
    st.write("• 4-7-8 breathing: inhale 4s, hold 7s, exhale 8s × 4 rounds")
    st.write("• Box breathing: 4 in / 4 hold / 4 out / 4 hold × 5 rounds")
    st.write("• Body scan: gently move attention from head to toes, release tension")

    st.divider()
    st.subheader("🎧 Generate a 5-minute guided meditation")
    st.caption("This creates a calm narration and plays it below. Timing is approximate.")

    colA, colB = st.columns([1,1])
    with colA:
        voice = st.selectbox("Voice", ["alloy", "verse", "aria"], index=0)
    with colB:
        out_name = st.text_input("Output filename", value="meditation_5min.mp3")

    if st.button("✨ Create meditation audio", type="primary"):
        with st.spinner("Generating audio (~10–20s)…"):
            try:
                from meditation_utils import generate_meditation_mp3
                path = generate_meditation_mp3(path=out_name, voice=voice)
                st.success("Meditation ready. Press play below.")
                st.audio(path)
            except Exception as e:
                st.error(f"Failed to generate audio: {e}")

    # If the file already exists from a previous run, offer to play it
    import os as _os
    if _os.path.exists(out_name):
        st.audio(out_name)

# ---------- GYM (WORKOUT SUGGESTIONS) ----------
elif chosen == "💪 Gym":
    st.markdown("<div class='page-intro'>💪 Gym</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Get personalized workout suggestions based on your mood and energy level.</div>", unsafe_allow_html=True)

    energy_level = st.selectbox("How's your energy level today?", ["Low", "Medium", "High"])
    workout_type = st.selectbox("What type of workout interests you?", ["Cardio", "Strength", "Yoga", "Mixed"])
    available_time = st.slider("Available time (minutes)", 10, 120, 30)

    if st.button("🏋️ Get Workout Plan"):
        # Simple workout suggestions based on inputs
        workouts = {
            "Low": {
                "Cardio": ["5-min gentle walk", "10-min stretching", "Light yoga flow"],
                "Strength": ["Bodyweight squats (3x10)", "Wall push-ups (3x8)", "Plank (30 sec)"],
                "Yoga": ["Sun salutations", "Cat-cow stretches", "Child's pose"],
                "Mixed": ["5-min walk + 5-min stretching", "Light squats + arm circles"]
            },
            "Medium": {
                "Cardio": ["15-min brisk walk", "10-min jumping jacks", "Dance workout"],
                "Strength": ["Push-ups (3x12)", "Lunges (3x10 each)", "Plank (45 sec)"],
                "Yoga": ["Vinyasa flow", "Warrior poses", "Balance poses"],
                "Mixed": ["10-min cardio + 10-min strength", "Circuit training"]
            },
            "High": {
                "Cardio": ["20-min run", "HIIT workout", "Cycling"],
                "Strength": ["Full body circuit", "Weight training", "Calisthenics"],
                "Yoga": ["Power yoga", "Advanced poses", "Flow sequences"],
                "Mixed": ["CrossFit-style workout", "Tabata training"]
            }
        }
        
        selected_workouts = workouts[energy_level][workout_type]
        
        st.markdown("### 🏋️‍♀️ Your Personalized Workout Plan")
        st.markdown(f"**Energy Level:** {energy_level}")
        st.markdown(f"**Workout Type:** {workout_type}")
        st.markdown(f"**Duration:** {available_time} minutes")
        
        st.markdown("#### 📋 Workout Routine:")
        for i, exercise in enumerate(selected_workouts, 1):
            st.markdown(f"{i}. {exercise}")
        
        st.markdown("#### 💡 Tips:")
        st.markdown("- Stay hydrated throughout your workout")
        st.markdown("- Listen to your body and rest when needed")
        st.markdown("- Warm up before and cool down after")
        st.markdown("- Have fun and enjoy the process!")

# ---------- RPS LAB ----------
elif chosen == "🪨 RPS Lab":
    import streamlit.components.v1 as components
    
    st.markdown("<div class='page-intro'>🪨📄✂️ RPS Lab</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>50 rocks, 50 papers, 50 scissors moving in a box. When they meet, the winner converts the loser.</div>", unsafe_allow_html=True)

    # HTML/JavaScript for smooth live animation
    rps_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body { margin: 0; padding: 0; background: black; }
            #canvas-container { display: flex; justify-content: center; align-items: center; background: black; }
            canvas { border: 3px solid white; background: black; }
            #controls { text-align: center; padding: 10px; background: #1e1e1e; color: white; }
            button { margin: 5px; padding: 10px 20px; font-size: 16px; cursor: pointer; }
            #counts { font-size: 18px; margin: 10px; }
        </style>
    </head>
    <body>
        <div id="controls">
            <div style="margin-bottom: 10px;">
                <label style="color: white; font-size: 16px; margin-right: 10px;">Place your bet:</label>
                <button id="bet-rock" class="bet-btn" style="background: #4CAF50; color: white; border: 2px solid white;">🪨 Rock</button>
                <button id="bet-paper" class="bet-btn" style="background: #4CAF50; color: white; border: 2px solid white;">📄 Paper</button>
                <button id="bet-scissors" class="bet-btn" style="background: #4CAF50; color: white; border: 2px solid white;">✂️ Scissors</button>
                <span id="bet-display" style="color: #FFD700; font-size: 18px; font-weight: bold; margin-left: 15px;"></span>
            </div>
            <button id="randomize">🔁 Randomize</button>
            <button id="play">▶️ Play</button>
            <button id="stop">⏸️ Stop</button>
            <div id="counts">🪨 <span id="rock-count">50</span> · 📄 <span id="paper-count">50</span> · ✂️ <span id="scissor-count">50</span></div>
        </div>
        <div id="canvas-container">
            <canvas id="canvas" width="800" height="800"></canvas>
        </div>
        <script>
            const canvas = document.getElementById('canvas');
            const ctx = canvas.getContext('2d');
            const N_PER_TYPE = 50;
            const SPEED = 2;
            const COLLISION_DIST = 30;
            const beats = {rock: 'scissors', scissors: 'paper', paper: 'rock'};
            const emojis = {rock: '🪨', paper: '📄', scissors: '✂️'};
            
            let particles = [];
            let isRunning = false;
            let animationId = null;
            let userBet = null;
            
            function initParticles() {
                particles = [];
                for (let i = 0; i < N_PER_TYPE; i++) {
                    particles.push({
                        type: 'rock',
                        x: Math.random() * canvas.width,
                        y: Math.random() * canvas.height,
                        vx: (Math.random() - 0.5) * SPEED,
                        vy: (Math.random() - 0.5) * SPEED
                    });
                }
                for (let i = 0; i < N_PER_TYPE; i++) {
                    particles.push({
                        type: 'paper',
                        x: Math.random() * canvas.width,
                        y: Math.random() * canvas.height,
                        vx: (Math.random() - 0.5) * SPEED,
                        vy: (Math.random() - 0.5) * SPEED
                    });
                }
                for (let i = 0; i < N_PER_TYPE; i++) {
                    particles.push({
                        type: 'scissors',
                        x: Math.random() * canvas.width,
                        y: Math.random() * canvas.height,
                        vx: (Math.random() - 0.5) * SPEED,
                        vy: (Math.random() - 0.5) * SPEED
                    });
                }
            }
            
            function update() {
                // Move particles
                for (let p of particles) {
                    p.x += p.vx;
                    p.y += p.vy;
                    
                    // Bounce off walls
                    if (p.x < 0 || p.x > canvas.width) {
                        p.vx *= -1;
                        p.x = Math.max(0, Math.min(canvas.width, p.x));
                    }
                    if (p.y < 0 || p.y > canvas.height) {
                        p.vy *= -1;
                        p.y = Math.max(0, Math.min(canvas.height, p.y));
                    }
                }
                
                // Check collisions
                for (let i = 0; i < particles.length; i++) {
                    for (let j = i + 1; j < particles.length; j++) {
                        const dx = particles[i].x - particles[j].x;
                        const dy = particles[i].y - particles[j].y;
                        const dist = Math.sqrt(dx * dx + dy * dy);
                        
                        if (dist < COLLISION_DIST && particles[i].type !== particles[j].type) {
                            const a = particles[i].type;
                            const b = particles[j].type;
                            if (beats[a] === b) {
                                particles[j].type = a;
                            } else if (beats[b] === a) {
                                particles[i].type = b;
                            }
                        }
                    }
                }
            }
            
            function draw() {
                // Clear canvas
                ctx.fillStyle = 'black';
                ctx.fillRect(0, 0, canvas.width, canvas.height);
                
                // Draw border
                ctx.strokeStyle = 'white';
                ctx.lineWidth = 3;
                ctx.strokeRect(0, 0, canvas.width, canvas.height);
                
                // Draw particles
                ctx.font = '24px Arial';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                
                for (let p of particles) {
                    ctx.fillText(emojis[p.type], p.x, p.y);
                }
                
                // Calculate counts
                const counts = {rock: 0, paper: 0, scissors: 0};
                for (let p of particles) {
                    counts[p.type]++;
                }
                document.getElementById('rock-count').textContent = counts.rock;
                document.getElementById('paper-count').textContent = counts.paper;
                document.getElementById('scissor-count').textContent = counts.scissors;
                
                // Check for winner (one type has all particles)
                const total = particles.length;
                for (let type of ['rock', 'paper', 'scissors']) {
                    if (counts[type] === total) {
                        return type;
                    }
                }
                return null;
            }
            
            function animate() {
                if (isRunning) {
                    update();
                    const winner = draw();
                    
                    // Check if we have a winner
                    if (winner) {
                        stop();
                        const winnerNames = {rock: 'Rock', paper: 'Paper', scissors: 'Scissors'};
                        let message = winnerNames[winner] + ' won! 🏆\\n\\nAll 150 particles are now ' + winner + 's!';
                        
                        // Check if user bet correctly
                        if (userBet) {
                            if (userBet === winner) {
                                message += '\\n\\n🎉 Congratulations! You bet correctly on ' + winnerNames[winner] + '!';
                            } else {
                                message += '\\n\\n😔 You bet on ' + winnerNames[userBet] + ', but ' + winnerNames[winner] + ' won. Better luck next time!';
                            }
                        }
                        
                        alert(message);
                        resetBet();
                    } else {
                        animationId = requestAnimationFrame(animate);
                    }
                }
            }
            
            function setBet(type, buttonElement) {
                if (!isRunning) {
                    userBet = type;
                    // Update button styles
                    document.querySelectorAll('.bet-btn').forEach(btn => {
                        btn.style.background = '#4CAF50';
                        btn.style.border = '2px solid white';
                    });
                    buttonElement.style.background = '#FFD700';
                    buttonElement.style.border = '3px solid #FFD700';
                    
                    // Update bet display
                    const betDisplay = document.getElementById('bet-display');
                    betDisplay.textContent = `Your bet: ${emojis[type]} ${type.charAt(0).toUpperCase() + type.slice(1)}`;
                }
            }
            
            function start() {
                if (!isRunning) {
                    // Disable betting buttons when game starts
                    document.querySelectorAll('.bet-btn').forEach(btn => {
                        btn.disabled = true;
                        btn.style.opacity = '0.5';
                    });
                    isRunning = true;
                    animate();
                }
            }
            
            function stop() {
                isRunning = false;
                if (animationId) {
                    cancelAnimationFrame(animationId);
                }
                // Re-enable betting buttons
                document.querySelectorAll('.bet-btn').forEach(btn => {
                    btn.disabled = false;
                    btn.style.opacity = '1';
                });
            }
            
            function resetBet() {
                userBet = null;
                document.getElementById('bet-display').textContent = '';
                document.querySelectorAll('.bet-btn').forEach(btn => {
                    btn.style.background = '#4CAF50';
                    btn.style.border = '2px solid white';
                });
            }
            
            document.getElementById('bet-rock').addEventListener('click', (e) => setBet('rock', e.target));
            document.getElementById('bet-paper').addEventListener('click', (e) => setBet('paper', e.target));
            document.getElementById('bet-scissors').addEventListener('click', (e) => setBet('scissors', e.target));
            
            document.getElementById('randomize').addEventListener('click', () => {
                stop();
                resetBet();
                initParticles();
                draw();
            });
            
            document.getElementById('play').addEventListener('click', start);
            document.getElementById('stop').addEventListener('click', stop);
            
            // Initialize
            initParticles();
            draw();
        </script>
    </body>
    </html>
    """
    
    components.html(rps_html, height=900)

else:
    st.write("Select a page from the menu above.")

# Add some spacing at the bottom
st.markdown("<br><br>", unsafe_allow_html=True)
