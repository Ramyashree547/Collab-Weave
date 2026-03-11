"""
Secondary User UI Pages for the Collaboration Orchestration Platform.

This module provides UI components for Secondary Users (volunteers and NGOs):
- Collaboration dashboard showing active problems with AI-generated plans
- Volunteer panel for participation claiming and progress updates
- NGO panel for funding proposal creation

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 6.1, 6.2, 6.3, 6.4, 6.5
"""

import streamlit as st
import json
from typing import Optional
from database import queries
from services.collaboration_service import CollaborationService
from services.funding_service import FundingService


def render_collaboration_dashboard(db_path: str = "collaboration_platform.db"):
    """
    Render the collaboration dashboard showing active problems with plans.
    
    Displays all active problems with their AI-generated collaboration plans,
    showing problem type, urgency, status, and suggested roles to help
    Secondary Users identify opportunities to participate.
    
    Args:
        db_path: Path to the SQLite database
        
    Requirements: 5.1, 5.2
    """
    st.title("Collaboration Dashboard")
    st.write("View active community problems and their collaboration plans.")
    
    # Get all active problems
    problems = queries.get_all_active_problems(db_path=db_path)
    
    if not problems:
        st.info("No active problems at the moment. Check back later!")
        return
    
    st.write(f"Total active problems: {len(problems)}")
    st.divider()
    
    # Display each problem
    for problem in problems:
        problem_id = problem['id']
        
        # Get collaboration plan
        plan_record = queries.get_collaboration_plan(problem_id, db_path=db_path)
        plan = None
        if plan_record:
            try:
                plan = json.loads(plan_record['plan_data'])
            except:
                plan = None
        
        # Create expandable card for each problem
        with st.expander(f"Problem #{problem_id} - {problem['status']}", expanded=False):
            # Problem description
            st.markdown("**Problem Description:**")
            st.write(problem['translated_text'])
            st.caption(f"Submitted on: {problem['created_at'][:10]}")
            
            st.divider()
            
            # Display plan information if available
            if plan:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**Problem Type:**")
                    st.info(plan.get('problem_type', 'N/A'))
                
                with col2:
                    st.markdown("**Urgency:**")
                    urgency = plan.get('urgency', 'N/A')
                    if urgency == "Critical":
                        st.error(urgency)
                    elif urgency == "High":
                        st.warning(urgency)
                    else:
                        st.success(urgency)
                
                with col3:
                    st.markdown("**Status:**")
                    status = problem['status']
                    if status == "Reported":
                        st.markdown(f"🔵 {status}")
                    elif status == "Coordinating":
                        st.markdown(f"🟡 {status}")
                    elif status == "Fund Requested":
                        st.markdown(f"🟠 {status}")
                    elif status == "Funded":
                        st.markdown(f"🟢 {status}")
                    else:
                        st.markdown(f"⚪ {status}")
                
                st.divider()
                
                # Suggested roles
                st.markdown("**Suggested Roles:**")
                roles = plan.get('suggested_roles', {})
                
                col_v, col_n, col_c = st.columns(3)
                
                with col_v:
                    st.markdown("*Volunteers:*")
                    volunteers = roles.get('volunteers', [])
                    if volunteers:
                        for v in volunteers:
                            st.write(f"• {v}")
                    else:
                        st.write("None specified")
                
                with col_n:
                    st.markdown("*NGOs:*")
                    ngos = roles.get('ngo', [])
                    if ngos:
                        for n in ngos:
                            st.write(f"• {n}")
                    else:
                        st.write("None specified")
                
                with col_c:
                    st.markdown("*CSR/Companies:*")
                    csrs = roles.get('csr', [])
                    if csrs:
                        for c in csrs:
                            st.write(f"• {c}")
                    else:
                        st.write("None specified")
                
                st.divider()
                
                # Action phases
                st.markdown("**Action Phases:**")
                phases = plan.get('action_phases', [])
                if phases:
                    for i, phase in enumerate(phases, 1):
                        st.write(f"{i}. **{phase.get('phase', 'Phase')}**: {phase.get('description', '')}")
                        actors = phase.get('suggested_actors', [])
                        if actors:
                            st.caption(f"   Suggested actors: {', '.join(actors)}")
                else:
                    st.write("No phases specified")
                
                st.divider()
                
                # Participants
                participants = queries.get_participants(problem_id, db_path=db_path)
                st.markdown(f"**Current Participants:** {len(participants)}")
                if participants:
                    for participant in participants:
                        st.write(f"• {participant.get('name', 'Unknown')} ({participant.get('role', 'N/A')})")
            else:
                st.warning("No collaboration plan available for this problem.")
            
            # View details button
            if st.button("View Full Details", key=f"view_collab_{problem_id}"):
                st.session_state["selected_problem_id"] = problem_id
                st.session_state["view_mode"] = "volunteer"
                st.rerun()


def render_volunteer_panel(user_id: int, db_path: str = "collaboration_platform.db"):
    """
    Render the volunteer panel with participation claiming and progress updates.
    
    Allows volunteers to:
    - Claim participation on problems
    - Add progress updates to problems they're participating in
    - View their participation history
    
    Args:
        user_id: ID of the logged-in user
        db_path: Path to the SQLite database
        
    Requirements: 5.3, 5.4, 5.5, 5.6
    """
    st.title("Volunteer Panel")
    st.write("Claim participation on problems and track your contributions.")
    
    # Initialize service
    collab_service = CollaborationService(db_path=db_path)
    
    # Tabs for different actions
    tab1, tab2 = st.tabs(["Claim Participation", "My Participation"])
    
    with tab1:
        st.subheader("Claim Participation on a Problem")
        
        # Get all active problems
        problems = queries.get_all_active_problems(db_path=db_path)
        
        if not problems:
            st.info("No active problems available.")
        else:
            # Create selection dropdown
            problem_options = {
                f"Problem #{p['id']}: {p['translated_text'][:50]}...": p['id']
                for p in problems
            }
            
            selected_problem_label = st.selectbox(
                "Select a problem to participate in:",
                options=list(problem_options.keys())
            )
            
            if selected_problem_label:
                selected_problem_id = problem_options[selected_problem_label]
                
                # Show problem details
                selected_problem = next(p for p in problems if p['id'] == selected_problem_id)
                
                with st.expander("View Problem Details", expanded=True):
                    st.write(selected_problem['translated_text'])
                    st.caption(f"Status: {selected_problem['status']}")
                    
                    # Show collaboration plan
                    plan_record = queries.get_collaboration_plan(selected_problem_id, db_path=db_path)
                    if plan_record:
                        try:
                            plan = json.loads(plan_record['plan_data'])
                            st.markdown("**Suggested Volunteer Roles:**")
                            volunteers = plan.get('suggested_roles', {}).get('volunteers', [])
                            if volunteers:
                                for v in volunteers:
                                    st.write(f"• {v}")
                            else:
                                st.write("No specific roles suggested")
                        except:
                            pass
                
                # Claim participation button
                if st.button("Claim Participation", type="primary"):
                    success, message = collab_service.claim_participation(
                        problem_id=selected_problem_id,
                        user_id=user_id,
                        role="Volunteer"
                    )
                    
                    if success:
                        st.success(message)
                        st.balloons()
                        st.rerun()
                    else:
                        st.error(message)
    
    with tab2:
        st.subheader("My Participation")
        
        # Get problems where user is participating
        from database.schema import get_connection
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.id, p.translated_text, p.status, p.created_at, part.joined_at
            FROM problems p
            JOIN participation part ON p.id = part.problem_id
            WHERE part.user_id = ?
            ORDER BY part.joined_at DESC
        """, (user_id,))
        participating_problems = cursor.fetchall()
        conn.close()
        
        if not participating_problems:
            st.info("You are not participating in any problems yet.")
            st.write("Go to 'Claim Participation' to get started!")
        else:
            st.write(f"You are participating in {len(participating_problems)} problem(s).")
            st.divider()
            
            for problem in participating_problems:
                problem_id = problem['id']
                
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"**Problem #{problem_id}**")
                        text_preview = problem['translated_text'][:80]
                        if len(problem['translated_text']) > 80:
                            text_preview += "..."
                        st.write(text_preview)
                    
                    with col2:
                        status = problem['status']
                        if status == "Coordinating":
                            st.markdown(f"🟡 {status}")
                        elif status == "Fund Requested":
                            st.markdown(f"🟠 {status}")
                        elif status == "Funded":
                            st.markdown(f"🟢 {status}")
                        elif status == "Resolved":
                            st.markdown(f"✅ {status}")
                        else:
                            st.markdown(f"⚪ {status}")
                    
                    st.caption(f"Joined: {problem['joined_at'][:10]}")
                    
                    # Add progress update section
                    with st.expander("Add Progress Update"):
                        update_text = st.text_area(
                            "Update:",
                            key=f"update_{problem_id}",
                            placeholder="Describe your progress or activities..."
                        )
                        
                        if st.button("Submit Update", key=f"submit_{problem_id}"):
                            if update_text and update_text.strip():
                                success, message = collab_service.add_progress_update(
                                    problem_id=problem_id,
                                    user_id=user_id,
                                    update_text=update_text
                                )
                                
                                if success:
                                    st.success(message)
                                    st.rerun()
                                else:
                                    st.error(message)
                            else:
                                st.warning("Please enter an update before submitting.")
                    
                    # Show recent updates
                    with st.expander("View Progress Timeline"):
                        updates = queries.get_progress_updates(problem_id, db_path=db_path)
                        if updates:
                            # Show last 5 updates
                            recent_updates = sorted(updates, key=lambda x: x.get('timestamp', ''), reverse=True)[:5]
                            for update in recent_updates:
                                st.write(f"**{update.get('user_name', 'Unknown')}** ({update.get('timestamp', 'N/A')[:16]})")
                                st.write(update.get('update_text', ''))
                                st.write("")
                        else:
                            st.info("No updates yet.")
                    
                    st.divider()


def render_ngo_panel(user_id: int, db_path: str = "collaboration_platform.db"):
    """
    Render the NGO panel with proposal creation form.
    
    Allows NGO users to:
    - Create funding proposals linked to problems
    - View their submitted proposals
    - Track proposal status
    
    Args:
        user_id: ID of the logged-in user
        db_path: Path to the SQLite database
        
    Requirements: 6.1, 6.2, 6.3, 6.4, 6.5
    """
    st.title("NGO Panel")
    st.write("Create funding proposals and manage your NGO activities.")
    
    # Initialize service
    funding_service = FundingService(db_path=db_path)
    
    # Tabs for different actions
    tab1, tab2 = st.tabs(["Create Proposal", "My Proposals"])
    
    with tab1:
        st.subheader("Create Funding Proposal")
        
        # Get problems where NGO is participating or all active problems
        problems = queries.get_all_active_problems(db_path=db_path)
        
        if not problems:
            st.info("No active problems available for proposals.")
        else:
            # Create selection dropdown
            problem_options = {
                f"Problem #{p['id']}: {p['translated_text'][:50]}... (Status: {p['status']})": p['id']
                for p in problems
            }
            
            selected_problem_label = st.selectbox(
                "Select a problem for this proposal:",
                options=list(problem_options.keys())
            )
            
            if selected_problem_label:
                selected_problem_id = problem_options[selected_problem_label]
                
                # Show problem details
                selected_problem = next(p for p in problems if p['id'] == selected_problem_id)
                
                with st.expander("View Problem Details", expanded=False):
                    st.write(selected_problem['translated_text'])
                    st.caption(f"Status: {selected_problem['status']}")
                
                st.divider()
                
                # Proposal form
                st.markdown("**Proposal Details:**")
                
                description = st.text_area(
                    "Problem Summary and Proposal Description:",
                    height=100,
                    placeholder="Summarize the problem and describe your proposed solution..."
                )
                
                resources = st.text_area(
                    "Required Resources:",
                    height=80,
                    placeholder="List the resources needed (personnel, equipment, materials, etc.)..."
                )
                
                amount = st.number_input(
                    "Funding Amount Requested ($):",
                    min_value=0.0,
                    step=100.0,
                    format="%.2f"
                )
                
                impact = st.text_area(
                    "Expected Impact:",
                    height=80,
                    placeholder="Describe the expected outcomes and benefits..."
                )
                
                timeline = st.text_input(
                    "Project Timeline:",
                    placeholder="e.g., 3 months, 6 weeks, etc."
                )
                
                st.divider()
                
                # Submit button
                if st.button("Submit Proposal", type="primary"):
                    # Validate all fields
                    if not description or not description.strip():
                        st.error("Description is required")
                    elif not resources or not resources.strip():
                        st.error("Resources description is required")
                    elif amount <= 0:
                        st.error("Amount must be greater than zero")
                    elif not impact or not impact.strip():
                        st.error("Impact description is required")
                    elif not timeline or not timeline.strip():
                        st.error("Timeline is required")
                    else:
                        # Create proposal
                        success, proposal_id, message = funding_service.create_proposal(
                            ngo_id=user_id,
                            problem_id=selected_problem_id,
                            amount=amount,
                            description=description,
                            resources=resources,
                            impact=impact,
                            timeline=timeline
                        )
                        
                        if success:
                            st.success(message)
                            st.balloons()
                            st.info(f"Proposal ID: {proposal_id}")
                            st.write("Your proposal has been submitted for CSR review.")
                        else:
                            st.error(message)
    
    with tab2:
        st.subheader("My Proposals")
        
        # Get proposals created by this NGO
        from database.schema import get_connection
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, problem_id, amount, description, status, created_at
            FROM proposals
            WHERE ngo_id = ?
            ORDER BY created_at DESC
        """, (user_id,))
        proposals = cursor.fetchall()
        conn.close()
        
        if not proposals:
            st.info("You haven't created any proposals yet.")
            st.write("Go to 'Create Proposal' to submit a funding request.")
        else:
            st.write(f"Total proposals: {len(proposals)}")
            st.divider()
            
            for proposal in proposals:
                with st.container():
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.markdown(f"**Proposal #{proposal['id']}** (Problem #{proposal['problem_id']})")
                        desc_preview = proposal['description'][:60]
                        if len(proposal['description']) > 60:
                            desc_preview += "..."
                        st.write(desc_preview)
                    
                    with col2:
                        st.markdown(f"**${proposal['amount']:,.2f}**")
                    
                    with col3:
                        status = proposal['status']
                        if status == "Pending":
                            st.markdown(f"🟡 {status}")
                        elif status == "Approved":
                            st.markdown(f"🟢 {status}")
                        elif status == "Rejected":
                            st.markdown(f"🔴 {status}")
                        else:
                            st.markdown(f"⚪ {status}")
                    
                    st.caption(f"Submitted: {proposal['created_at'][:10]}")
                    
                    # Show full details in expander
                    with st.expander("View Full Proposal"):
                        st.markdown("**Description:**")
                        st.write(proposal['description'])
                        st.markdown(f"**Amount:** ${proposal['amount']:,.2f}")
                        st.markdown(f"**Status:** {proposal['status']}")
                    
                    st.divider()
