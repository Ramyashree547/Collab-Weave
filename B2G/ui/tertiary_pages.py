"""
Tertiary User UI Pages for the Collaboration Orchestration Platform.

This module provides UI components for Tertiary Users (CSR representatives):
- CSR funding panel showing pending proposals
- Proposal review with problem context and collaboration plans
- Funding approval/rejection functionality

Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7
"""

import streamlit as st
import json
from typing import Optional
from services.funding_service import FundingService


def render_csr_funding_panel(user_id: int, db_path: str = "collaboration_platform.db"):
    """
    Render the CSR funding panel showing pending proposals.
    
    Displays all pending NGO proposals with full problem context and
    collaboration plans. Allows CSR users to approve or reject proposals
    with funding amount input for approvals.
    
    Args:
        user_id: ID of the logged-in CSR user
        db_path: Path to the SQLite database
        
    Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7
    """
    st.title("CSR Funding Panel")
    st.write("Review and approve funding proposals from NGOs.")
    
    # Initialize service
    funding_service = FundingService(db_path=db_path)
    
    # Get all pending proposals
    proposals = funding_service.get_proposals_for_csr()
    
    if not proposals:
        st.info("No pending proposals at the moment. Check back later!")
        return
    
    st.write(f"Total pending proposals: {len(proposals)}")
    st.divider()
    
    # Display each proposal
    for proposal in proposals:
        proposal_id = proposal['id']
        problem = proposal.get('problem', {})
        ngo = proposal.get('ngo', {})
        
        # Create expandable card for each proposal
        with st.expander(
            f"Proposal #{proposal_id} - ${proposal['amount']:,.2f} (Problem #{proposal['problem_id']})",
            expanded=False
        ):
            # NGO Information
            st.markdown("### NGO Information")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**NGO Name:**")
                st.write(ngo.get('name', 'Unknown'))
            
            with col2:
                st.markdown("**Contact:**")
                st.write(ngo.get('email', 'N/A'))
            
            st.divider()
            
            # Proposal Details
            st.markdown("### Proposal Details")
            
            st.markdown("**Problem Summary & Description:**")
            st.write(proposal.get('description', 'N/A'))
            
            st.markdown("**Required Resources:**")
            st.write(proposal.get('resources', 'N/A'))
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Requested Amount:**")
                st.info(f"${proposal['amount']:,.2f}")
            
            with col2:
                st.markdown("**Timeline:**")
                st.info(proposal.get('timeline', 'N/A'))
            
            st.markdown("**Expected Impact:**")
            st.write(proposal.get('impact', 'N/A'))
            
            st.caption(f"Submitted on: {proposal.get('created_at', 'N/A')[:10]}")
            
            st.divider()
            
            # Problem Context
            st.markdown("### Problem Context")
            
            if problem:
                st.markdown("**Original Problem Description:**")
                st.write(problem.get('translated_text', 'N/A'))
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Problem Status:**")
                    status = problem.get('status', 'N/A')
                    if status == "Fund Requested":
                        st.markdown(f"🟠 {status}")
                    else:
                        st.markdown(f"⚪ {status}")
                
                with col2:
                    st.markdown("**Reported On:**")
                    st.write(problem.get('created_at', 'N/A')[:10])
                
                st.divider()
                
                # Collaboration Plan
                plan = problem.get('collaboration_plan')
                if plan:
                    st.markdown("### AI-Generated Collaboration Plan")
                    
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
                        st.markdown("**Affected Stakeholders:**")
                        stakeholders = plan.get('affected_stakeholders', [])
                        if stakeholders:
                            st.write(f"{len(stakeholders)} groups")
                        else:
                            st.write("N/A")
                    
                    # Action Phases
                    with st.expander("View Action Phases", expanded=False):
                        phases = plan.get('action_phases', [])
                        if phases:
                            for i, phase in enumerate(phases, 1):
                                st.write(f"**{i}. {phase.get('phase', 'Phase')}**")
                                st.write(phase.get('description', ''))
                                actors = phase.get('suggested_actors', [])
                                if actors:
                                    st.caption(f"Suggested actors: {', '.join(actors)}")
                                st.write("")
                        else:
                            st.write("No phases specified")
                    
                    # Required Actions
                    with st.expander("View Required Actions", expanded=False):
                        actions = plan.get('required_actions', [])
                        if actions:
                            for action in actions:
                                st.write(f"• {action}")
                        else:
                            st.write("No actions specified")
                    
                    # Checkpoints
                    with st.expander("View Progress Checkpoints", expanded=False):
                        checkpoints = plan.get('checkpoints', [])
                        if checkpoints:
                            for checkpoint in checkpoints:
                                st.write(f"• {checkpoint}")
                        else:
                            st.write("No checkpoints specified")
                else:
                    st.warning("No collaboration plan available for this problem.")
            else:
                st.warning("Problem context not available.")
            
            st.divider()
            
            # Funding Decision Section
            st.markdown("### Funding Decision")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Approve section
                st.markdown("**Approve Funding**")
                
                # Amount input with default as requested amount
                approved_amount = st.number_input(
                    "Approved Amount ($):",
                    min_value=0.0,
                    value=float(proposal['amount']),
                    step=100.0,
                    format="%.2f",
                    key=f"amount_{proposal_id}"
                )
                
                if st.button("✅ Approve", type="primary", key=f"approve_{proposal_id}"):
                    if approved_amount <= 0:
                        st.error("Amount must be greater than zero")
                    else:
                        success, message = funding_service.approve_funding(
                            csr_id=user_id,
                            proposal_id=proposal_id,
                            amount=approved_amount
                        )
                        
                        if success:
                            st.success(message)
                            st.balloons()
                            st.info(f"Approved ${approved_amount:,.2f} for Proposal #{proposal_id}")
                            st.rerun()
                        else:
                            st.error(message)
            
            with col2:
                # Reject section
                st.markdown("**Reject Proposal**")
                st.write("")  # Spacing
                st.write("")  # Spacing
                
                if st.button("❌ Reject", key=f"reject_{proposal_id}"):
                    success, message = funding_service.reject_proposal(proposal_id=proposal_id)
                    
                    if success:
                        st.warning(message)
                        st.info(f"Proposal #{proposal_id} has been rejected")
                        st.rerun()
                    else:
                        st.error(message)
