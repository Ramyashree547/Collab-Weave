# Requirements Document

## Introduction

This document specifies requirements for an AI-assisted Collaboration Orchestration Platform prototype that demonstrates emergent coordination between three stakeholder sectors: Primary Users (need reporters), Secondary Users (volunteers/NGOs), and Tertiary Users (CSR/companies). The system transforms unstructured community problems into structured multi-stakeholder collaboration workflows using AI-generated guidance plans.

## Glossary

- **Platform**: The Collaboration Orchestration Platform system
- **Primary_User**: Individual reporting a community problem or need
- **Secondary_User**: Volunteer or NGO member who participates in problem resolution
- **Tertiary_User**: CSR representative or company providing funding
- **Collaboration_Plan**: AI-generated structured guidance for coordinating problem resolution
- **Problem_Report**: Submitted issue from a Primary User, including original and translated text
- **Proposal**: Funding request created by an NGO linked to a specific problem
- **Participation**: Record of a Secondary User's involvement in resolving a problem
- **Progress_Update**: Status change or activity log entry for a problem

## Requirements

### Requirement 1: User Registration and Authentication

**User Story:** As any user, I want to register and login to the platform, so that I can access role-specific features.

#### Acceptance Criteria

1. WHEN a user registers, THE Platform SHALL collect name, email, password, and role (Primary, Secondary, or Tertiary)
2. WHERE a user selects Secondary role, THE Platform SHALL prompt for subtype selection (Volunteer or NGO)
3. WHEN a user submits valid registration data, THE Platform SHALL create a user account and store credentials
4. WHEN a user attempts to register with an existing email, THE Platform SHALL reject the registration and display an error message
5. WHEN a user provides valid login credentials, THE Platform SHALL authenticate the user and establish a session
6. WHEN a user provides invalid login credentials, THE Platform SHALL reject the login and display an error message

### Requirement 2: Problem Submission with Speech and Translation

**User Story:** As a Primary User, I want to submit problems using speech in my local language, so that language barriers do not prevent me from reporting issues.

#### Acceptance Criteria

1. WHEN a Primary User accesses the submission interface, THE Platform SHALL provide options for text input or voice recording
2. WHEN a Primary User records speech, THE Platform SHALL convert the speech to text using speech recognition
3. WHEN speech is converted to text, THE Platform SHALL detect the source language automatically
4. WHEN the source language is detected, THE Platform SHALL translate the text into English
5. WHEN translation is complete, THE Platform SHALL display both the original text and translated version to the user for confirmation
6. WHEN a Primary User confirms the submission, THE Platform SHALL store the problem report with both original and translated text
7. IF speech recognition or translation fails, THEN THE Platform SHALL display an error message and allow retry or manual text entry

### Requirement 3: AI Collaboration Plan Generation

**User Story:** As a Primary User, I want the system to automatically generate a structured collaboration plan for my problem, so that appropriate stakeholders can coordinate effectively.

#### Acceptance Criteria

1. WHEN a Problem Report is submitted, THE Platform SHALL invoke the AI engine to analyze the problem
2. WHEN the AI engine processes a problem, THE Platform SHALL extract structured context including problem type, urgency level, affected stakeholders, required actions, and dependencies
3. WHEN structured context is extracted, THE Platform SHALL generate a Collaboration Plan containing action phases, suggested roles, recommended volunteer/NGO involvement, coordination sequence, and progress checkpoints
4. WHEN the Collaboration Plan is generated, THE Platform SHALL store it linked to the problem report
5. WHEN the Collaboration Plan is displayed, THE Platform SHALL format it as a structured card with clearly labeled sections
6. IF the AI API is unavailable, THEN THE Platform SHALL use template-based simulation to generate a structured plan

### Requirement 4: Problem Tracking Dashboard for Primary Users

**User Story:** As a Primary User, I want to view the status and progress of my submitted problems, so that I can track resolution efforts.

#### Acceptance Criteria

1. WHEN a Primary User accesses their dashboard, THE Platform SHALL display all problems submitted by that user
2. WHEN displaying problems, THE Platform SHALL show current status (Reported, Coordinating, Fund Requested, Funded, Resolved)
3. WHEN displaying problems, THE Platform SHALL show assigned volunteers and NGO participants
4. WHEN displaying problems, THE Platform SHALL show a progress timeline with all updates
5. WHEN a Primary User selects a problem, THE Platform SHALL display the full Collaboration Plan and detailed progress history

### Requirement 5: Problem Discovery and Participation for Secondary Users

**User Story:** As a Secondary User, I want to view AI-structured problems and claim participation, so that I can contribute to problem resolution.

#### Acceptance Criteria

1. WHEN a Secondary User accesses the collaboration dashboard, THE Platform SHALL display all active problems with their Collaboration Plans
2. WHEN displaying problems, THE Platform SHALL show problem type, urgency, current status, and suggested roles
3. WHEN a Secondary User selects a problem, THE Platform SHALL display the full Collaboration Plan with action phases
4. WHEN a Secondary User claims participation, THE Platform SHALL record the participation and update the problem status
5. WHEN a Secondary User is participating in a problem, THE Platform SHALL allow them to add progress updates
6. WHEN a Secondary User adds a progress update, THE Platform SHALL store the update with timestamp and make it visible to all stakeholders

### Requirement 6: NGO Funding Proposal Creation

**User Story:** As an NGO (Secondary User with NGO subtype), I want to create funding proposals linked to problems, so that I can request resources for resolution efforts.

#### Acceptance Criteria

1. WHERE a Secondary User has NGO subtype, THE Platform SHALL provide access to proposal creation features
2. WHEN an NGO creates a proposal, THE Platform SHALL require problem linkage, problem summary, required resources, funding amount, expected impact, and timeline
3. WHEN an NGO submits a proposal, THE Platform SHALL store it linked to the problem and set status to Pending
4. WHEN a proposal is created, THE Platform SHALL update the problem status to Fund Requested
5. WHEN an NGO views their proposals, THE Platform SHALL display all proposals with current funding status

### Requirement 7: CSR Funding Review and Approval

**User Story:** As a Tertiary User, I want to review NGO proposals and provide funding, so that I can support community problem resolution through CSR initiatives.

#### Acceptance Criteria

1. WHEN a Tertiary User accesses the funding panel, THE Platform SHALL display all pending NGO proposals
2. WHEN displaying proposals, THE Platform SHALL show problem summary, NGO details, requested amount, expected impact, and timeline
3. WHEN a Tertiary User selects a proposal, THE Platform SHALL display the full problem context and Collaboration Plan
4. WHEN a Tertiary User approves funding, THE Platform SHALL record the funding commitment with amount and approval status
5. WHEN funding is approved, THE Platform SHALL update the proposal status to Approved and problem status to Funded
6. WHEN a Tertiary User rejects a proposal, THE Platform SHALL update the proposal status to Rejected
7. WHEN funding status changes, THE Platform SHALL make the update visible to all stakeholders

### Requirement 8: Multi-Stakeholder Status Visibility

**User Story:** As any user, I want to see real-time status updates across the collaboration workflow, so that I understand current progress and next steps.

#### Acceptance Criteria

1. WHEN any stakeholder views a problem, THE Platform SHALL display the current status with appropriate badge styling
2. WHEN status changes occur, THE Platform SHALL update all relevant dashboards immediately
3. WHEN a problem progresses through workflow stages, THE Platform SHALL maintain a complete timeline of all status transitions
4. WHEN displaying timelines, THE Platform SHALL show timestamps, actor names, and action descriptions
5. THE Platform SHALL ensure status visibility follows this flow: Reported → Coordinating → Fund Requested → Funded → Resolved

### Requirement 9: Database Persistence and Data Integrity

**User Story:** As a system administrator, I want all data persisted reliably in SQLite, so that the prototype maintains state across sessions.

#### Acceptance Criteria

1. THE Platform SHALL use SQLite for all data persistence
2. WHEN the Platform initializes, THE Platform SHALL create required tables if they do not exist
3. THE Platform SHALL maintain tables for users, problems, collaboration plans, participation records, proposals, funding records, and progress updates
4. WHEN storing data, THE Platform SHALL enforce referential integrity between related entities
5. WHEN querying data, THE Platform SHALL use parameterized queries to prevent SQL injection
6. THE Platform SHALL handle database errors gracefully and display user-friendly error messages

### Requirement 10: Streamlit UI and Navigation

**User Story:** As any user, I want a clean, intuitive interface with clear navigation, so that I can easily access relevant features for my role.

#### Acceptance Criteria

1. THE Platform SHALL use Streamlit for the user interface
2. THE Platform SHALL provide sidebar navigation with role-appropriate menu items
3. THE Platform SHALL include pages for Login/Register, Submit Problem, My Reports, Collaboration Dashboard, Volunteer/NGO Panel, CSR Funding Panel
4. WHEN a user is not authenticated, THE Platform SHALL restrict access to authenticated pages
5. WHEN displaying status information, THE Platform SHALL use color-coded badges for visual clarity
6. WHEN displaying collaboration plans, THE Platform SHALL use expandable sections for detailed information
7. THE Platform SHALL be runnable locally with the command: streamlit run app.py

### Requirement 11: Local Execution and Deployment Simplicity

**User Story:** As a developer, I want the prototype to run locally with minimal setup, so that I can quickly demonstrate the system.

#### Acceptance Criteria

1. THE Platform SHALL run entirely on a local machine without external service dependencies
2. THE Platform SHALL provide a requirements.txt file listing all Python dependencies
3. THE Platform SHALL provide a database initialization script that creates the schema
4. THE Platform SHALL include clear run instructions in a README file
5. WHEN dependencies are installed, THE Platform SHALL start successfully with: streamlit run app.py
6. THE Platform SHALL use simple session-based authentication without complex security infrastructure
7. WHERE external APIs are unavailable, THE Platform SHALL use mock implementations or template-based simulation
