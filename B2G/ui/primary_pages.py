"""
Primary User UI Pages for the Collaboration Orchestration Platform.

This module provides UI components for Primary Users (problem reporters):
- Problem submission with text input and voice recording options
- Dashboard showing all user problems with status badges
- Detailed problem view with collaboration plan and timeline

Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 4.1, 4.2, 4.3, 4.4, 4.5
"""

import streamlit as st
from typing import Optional
from services.problem_service import ProblemService
from ai_engine.speech_processor import SpeechProcessor
from ai_engine.translator import Translator


def render_submit_problem(user_id: int, db_path: str = "collaboration_platform.db"):
    """
    Render the problem submission interface for Primary Users.
    
    Provides options for text input or voice recording, integrates speech
    processor and translator, and displays original and translated text
    for confirmation before submission.
    
    Args:
        user_id: ID of the logged-in user
        db_path: Path to the SQLite database
        
    Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6
    """
    st.title("Submit a Problem")
    st.write("Report a community problem or need. You can type or use voice recording.")
    
    # Initialize services
    problem_service = ProblemService(db_path=db_path, use_mock_ai=True)
    speech_processor = SpeechProcessor()
    translator = Translator()
    
    # Input method selection
    input_method = st.radio(
        "Choose input method:",
        ["Text Input", "Voice Recording"],
        horizontal=True
    )
    
    original_text = ""
    
    if input_method == "Text Input":
        # Text input option
        original_text = st.text_area(
            "Describe the problem:",
            height=150,
            placeholder="Enter your problem description in any language..."
        )
    
    else:
        # Voice recording option
        st.info("Voice recording feature requires microphone access and internet connection for speech recognition.")
        
        # File upload for audio (simpler than real-time recording in Streamlit)
        audio_file = st.file_uploader(
            "Upload audio file (WAV format recommended):",
            type=["wav", "mp3", "flac", "ogg"]
        )
        
        if audio_file is not None:
            # Save uploaded file temporarily
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                tmp_file.write(audio_file.read())
                tmp_path = tmp_file.name
            
            try:
                # Process audio to text
                with st.spinner("Converting speech to text..."):
                    success, text, message = speech_processor.process_audio(tmp_path)
                
                if success:
                    st.success(message)
                    original_text = text
                    st.text_area("Recognized text:", value=text, height=100, disabled=True)
                else:
                    st.error(message)
            
            finally:
                # Clean up temporary file
                try:
                    os.unlink(tmp_path)
                except:
                    pass
    
    # Translation and confirmation section
    if original_text and original_text.strip():
        st.divider()
        st.subheader("Translation and Confirmation")
        
        # Translate button
        if st.button("Translate and Preview", type="primary"):
            with st.spinner("Detecting language and translating..."):
                success, translated_text, source_lang, message = translator.translate_to_english(original_text)
            
            if success:
                # Store in session state for submission
                st.session_state["original_text"] = original_text
                st.session_state["translated_text"] = translated_text
                st.session_state["source_lang"] = source_lang
                
                st.success(message)
                
                # Display both versions
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Original Text:**")
                    st.info(original_text)
                    if source_lang != 'en':
                        st.caption(f"Detected language: {source_lang}")
                
                with col2:
                    st.markdown("**English Translation:**")
                    st.info(translated_text)
            else:
                st.error(message)
                st.warning("You can still submit the problem using the original text.")
                # Store original text as both versions if translation fails
                st.session_state["original_text"] = original_text
                st.session_state["translated_text"] = original_text
                st.session_state["source_lang"] = 'en'
    
    # Submission section
    if "translated_text" in st.session_state and st.session_state["translated_text"]:
        st.divider()
        
        if st.button("Submit Problem", type="primary"):
            with st.spinner("Submitting problem and generating collaboration plan..."):
                success, problem_id, message = problem_service.submit_problem(
                    user_id=user_id,
                    original_text=st.session_state["original_text"],
                    translated_text=st.session_state["translated_text"]
                )
            
            if success:
                st.success(message)
                st.balloons()
                st.info(f"Problem ID: {problem_id}")
                st.write("Your problem has been submitted and a collaboration plan has been generated.")
                st.write("You can view it in the 'My Reports' section.")
                
                # Clear session state
                del st.session_state["original_text"]
                del st.session_state["translated_text"]
                del st.session_state["source_lang"]
            else:
                st.error(message)


def render_my_reports(user_id: int, db_path: str = "collaboration_platform.db"):
    """
    Render the dashboard showing all user problems with status badges.
    
    Displays all problems submitted by the user with current status,
    participant count, and update count. Provides navigation to detailed views.
    
    Args:
        user_id: ID of the logged-in user
        db_path: Path to the SQLite database
        
    Requirements: 4.1, 4.2, 4.3, 4.4, 4.5
    """
    st.title("My Reports")
    st.write("View all your submitted problems and their current status.")
    
    # Initialize service
    problem_service = ProblemService(db_path=db_path, use_mock_ai=True)
    
    # Get user's problems
    problems = problem_service.get_user_problems(user_id)
    
    if not problems:
        st.info("You haven't submitted any problems yet.")
        st.write("Go to 'Submit Problem' to report a community issue.")
        return
    
    # Display problems
    st.write(f"Total problems: {len(problems)}")
    st.divider()
    
    for problem in problems:
        # Create a card-like display for each problem
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**Problem #{problem['id']}**")
                # Show truncated text
                text_preview = problem['translated_text'][:100]
                if len(problem['translated_text']) > 100:
                    text_preview += "..."
                st.write(text_preview)
            
            with col2:
                # Status badge with color coding
                status = problem['status']
                if status == "Reported":
                    st.markdown(f"🔵 **{status}**")
                elif status == "Coordinating":
                    st.markdown(f"🟡 **{status}**")
                elif status == "Fund Requested":
                    st.markdown(f"🟠 **{status}**")
                elif status == "Funded":
                    st.markdown(f"🟢 **{status}**")
                elif status == "Resolved":
                    st.markdown(f"✅ **{status}**")
                else:
                    st.markdown(f"⚪ **{status}**")
            
            with col3:
                # View details button
                if st.button("View Details", key=f"view_{problem['id']}"):
                    st.session_state["selected_problem_id"] = problem['id']
                    st.rerun()
            
            # Additional info
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.caption(f"📅 {problem['created_at'][:10]}")
            with col_b:
                st.caption(f"👥 {problem['participant_count']} participants")
            with col_c:
                st.caption(f"📝 {problem['update_count']} updates")
            
            st.divider()


def render_problem_details(problem_id: int, db_path: str = "collaboration_platform.db"):
    """
    Render detailed problem view with collaboration plan and timeline.
    
    Shows complete problem information including:
    - Original and translated text
    - Current status
    - AI-generated collaboration plan
    - List of participants
    - Progress timeline with all updates
    
    Args:
        problem_id: ID of the problem to display
        db_path: Path to the SQLite database
        
    Requirements: 4.1, 4.2, 4.3, 4.4, 4.5
    """
    # Initialize service
    problem_service = ProblemService(db_path=db_path, use_mock_ai=True)
    
    # Get problem details
    problem = problem_service.get_problem_details(problem_id)
    
    if not problem:
        st.error("Problem not found.")
        if st.button("← Back to My Reports"):
            if "selected_problem_id" in st.session_state:
                del st.session_state["selected_problem_id"]
            st.rerun()
        return
    
    # Header with back button
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("← Back"):
            if "selected_problem_id" in st.session_state:
                del st.session_state["selected_problem_id"]
            st.rerun()
    with col2:
        st.title(f"Problem #{problem_id}")
    
    # Status badge
    status = problem['status']
    if status == "Reported":
        st.markdown(f"### Status: 🔵 {status}")
    elif status == "Coordinating":
        st.markdown(f"### Status: 🟡 {status}")
    elif status == "Fund Requested":
        st.markdown(f"### Status: 🟠 {status}")
    elif status == "Funded":
        st.markdown(f"### Status: 🟢 {status}")
    elif status == "Resolved":
        st.markdown(f"### Status: ✅ {status}")
    else:
        st.markdown(f"### Status: ⚪ {status}")
    
    st.caption(f"Submitted on: {problem['created_at']}")
    
    st.divider()
    
    # Problem description
    st.subheader("Problem Description")
    
    # Show both original and translated if different
    if problem['original_text'] != problem['translated_text']:
        tab1, tab2 = st.tabs(["English Translation", "Original Text"])
        with tab1:
            st.write(problem['translated_text'])
        with tab2:
            st.write(problem['original_text'])
    else:
        st.write(problem['translated_text'])
    
    st.divider()
    
    # Collaboration plan
    st.subheader("Collaboration Plan")
    
    if problem.get('collaboration_plan'):
        plan = problem['collaboration_plan']
        
        # Display plan in expandable sections
        with st.expander("📋 Problem Analysis", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Type:** {plan.get('problem_type', 'N/A')}")
                st.markdown(f"**Urgency:** {plan.get('urgency', 'N/A')}")
            with col2:
                stakeholders = plan.get('affected_stakeholders', [])
                st.markdown(f"**Affected Stakeholders:** {', '.join(stakeholders) if stakeholders else 'N/A'}")
        
        with st.expander("🎯 Required Actions"):
            actions = plan.get('required_actions', [])
            if actions:
                for i, action in enumerate(actions, 1):
                    st.write(f"{i}. {action}")
            else:
                st.write("No actions specified")
        
        with st.expander("📅 Action Phases"):
            phases = plan.get('action_phases', [])
            if phases:
                for phase in phases:
                    st.markdown(f"**{phase.get('phase', 'Phase')}**")
                    st.write(phase.get('description', ''))
                    actors = phase.get('suggested_actors', [])
                    if actors:
                        st.caption(f"Suggested actors: {', '.join(actors)}")
                    st.write("")
            else:
                st.write("No phases specified")
        
        with st.expander("👥 Suggested Roles"):
            roles = plan.get('suggested_roles', {})
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**Volunteers:**")
                volunteers = roles.get('volunteers', [])
                if volunteers:
                    for v in volunteers:
                        st.write(f"• {v}")
                else:
                    st.write("None specified")
            with col2:
                st.markdown("**NGOs:**")
                ngos = roles.get('ngo', [])
                if ngos:
                    for n in ngos:
                        st.write(f"• {n}")
                else:
                    st.write("None specified")
            with col3:
                st.markdown("**CSR/Companies:**")
                csrs = roles.get('csr', [])
                if csrs:
                    for c in csrs:
                        st.write(f"• {c}")
                else:
                    st.write("None specified")
        
        with st.expander("🔗 Dependencies"):
            dependencies = plan.get('dependencies', [])
            if dependencies:
                for i, dep in enumerate(dependencies, 1):
                    st.write(f"{i}. {dep}")
            else:
                st.write("No dependencies specified")
        
        with st.expander("✓ Progress Checkpoints"):
            checkpoints = plan.get('checkpoints', [])
            if checkpoints:
                for i, checkpoint in enumerate(checkpoints, 1):
                    st.write(f"{i}. {checkpoint}")
            else:
                st.write("No checkpoints specified")
    else:
        st.info("No collaboration plan available for this problem.")
    
    st.divider()
    
    # Participants
    st.subheader("Participants")
    participants = problem.get('participants', [])
    
    if participants:
        for participant in participants:
            col1, col2, col3 = st.columns([2, 1, 2])
            with col1:
                st.write(f"👤 {participant.get('name', 'Unknown')}")
            with col2:
                st.write(f"Role: {participant.get('role', 'N/A')}")
            with col3:
                st.caption(f"Joined: {participant.get('joined_at', 'N/A')[:10]}")
    else:
        st.info("No participants yet. Waiting for volunteers or NGOs to join.")
    
    st.divider()
    
    # Progress timeline
    st.subheader("Progress Timeline")
    updates = problem.get('progress_updates', [])
    
    if updates:
        # Sort by timestamp (newest first)
        sorted_updates = sorted(updates, key=lambda x: x.get('timestamp', ''), reverse=True)
        
        for update in sorted_updates:
            with st.container():
                col1, col2 = st.columns([1, 4])
                with col1:
                    st.caption(update.get('timestamp', 'N/A')[:16])
                with col2:
                    st.write(f"**{update.get('user_name', 'System')}:** {update.get('update_text', '')}")
                st.write("")
    else:
        st.info("No progress updates yet.")
