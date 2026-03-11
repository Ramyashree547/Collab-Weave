# Design Document: Collaboration Orchestration Platform

## Overview

The Collaboration Orchestration Platform is a Python-based prototype that demonstrates AI-assisted coordination between three stakeholder groups. The system uses Streamlit for rapid UI development, SQLite for local data persistence, and integrates speech recognition and translation capabilities to remove language barriers. The core innovation is an AI Collaboration Engine that transforms unstructured problem reports into structured coordination plans, enabling emergent multi-stakeholder collaboration.

The architecture prioritizes simplicity and modularity to enable rapid prototyping while demonstrating the full workflow: problem submission → AI analysis → volunteer coordination → NGO funding proposals → CSR funding approval → resolution tracking.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI Layer                       │
│  (Login, Submit, Dashboard, Volunteer Panel, CSR Panel)     │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   Application Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Auth Service │  │ Problem Svc  │  │ Funding Svc  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                  AI Collaboration Engine                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Speech→Text  │  │ Translation  │  │ Plan Gen     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    Data Access Layer                         │
│                    (SQLite Database)                         │
└─────────────────────────────────────────────────────────────┘
```

### Module Structure

```
collaboration-platform/
├── app.py                          # Main Streamlit application entry point
├── requirements.txt                # Python dependencies
├── README.md                       # Setup and run instructions
├── init_db.py                      # Database initialization script
├── database/
│   ├── __init__.py
│   ├── schema.py                   # Table definitions and creation
│   └── queries.py                  # Database access functions
├── services/
│   ├── __init__.py
│   ├── auth_service.py             # User registration and authentication
│   ├── problem_service.py          # Problem submission and tracking
│   ├── collaboration_service.py    # Participation and progress updates
│   └── funding_service.py          # Proposals and CSR funding
├── ai_engine/
│   ├── __init__.py
│   ├── speech_processor.py         # Speech-to-text conversion
│   ├── translator.py               # Language detection and translation
│   └── plan_generator.py           # AI collaboration plan generation
└── ui/
    ├── __init__.py
    ├── auth_pages.py               # Login and registration UI
    ├── primary_pages.py            # Problem submission and tracking
    ├── secondary_pages.py          # Volunteer/NGO dashboard
    └── tertiary_pages.py           # CSR funding panel
```

## Components and Interfaces

### 1. Database Layer (database/)

**schema.py**
- Defines SQLite table schemas
- Creates tables on initialization
- Tables: users, problems, collaboration_plans, participation, proposals, funding, progress_updates

**queries.py**
- Provides CRUD operations for all entities
- Uses parameterized queries for security
- Returns dictionaries or lists of dictionaries

Key functions:
```python
# User operations
create_user(name, email, password, role, subtype=None) -> int
get_user_by_email(email) -> dict | None
authenticate_user(email, password) -> dict | None

# Problem operations
create_problem(user_id, original_text, translated_text) -> int
get_problems_by_user(user_id) -> list[dict]
get_all_active_problems() -> list[dict]
update_problem_status(problem_id, status) -> None

# Collaboration plan operations
create_collaboration_plan(problem_id, plan_data) -> int
get_collaboration_plan(problem_id) -> dict | None

# Participation operations
create_participation(problem_id, user_id, role) -> int
get_participants(problem_id) -> list[dict]

# Proposal operations
create_proposal(ngo_id, problem_id, amount, description, timeline) -> int
get_pending_proposals() -> list[dict]
update_proposal_status(proposal_id, status) -> None

# Funding operations
create_funding(csr_id, proposal_id, amount, approval_status) -> int
update_funding_status(funding_id, status) -> None

# Progress updates
add_progress_update(problem_id, user_id, update_text) -> int
get_progress_updates(problem_id) -> list[dict]
```

### 2. Authentication Service (services/auth_service.py)

Handles user registration, login, and session management.

```python
class AuthService:
    def register_user(name, email, password, role, subtype=None) -> tuple[bool, str]
        # Validates input
        # Checks for duplicate email
        # Hashes password
        # Creates user record
        # Returns (success, message)
    
    def login_user(email, password) -> tuple[bool, dict | None, str]
        # Authenticates credentials
        # Returns (success, user_data, message)
    
    def hash_password(password) -> str
        # Simple hash for prototype (not production-grade)
    
    def verify_password(password, hashed) -> bool
        # Verifies password against hash
```

### 3. Problem Service (services/problem_service.py)

Manages problem submission, retrieval, and status updates.

```python
class ProblemService:
    def submit_problem(user_id, original_text, translated_text) -> tuple[bool, int | None, str]
        # Creates problem record
        # Triggers AI collaboration plan generation
        # Returns (success, problem_id, message)
    
    def get_user_problems(user_id) -> list[dict]
        # Retrieves all problems for a user
        # Enriches with participant and status data
    
    def get_problem_details(problem_id) -> dict
        # Retrieves full problem with plan and updates
    
    def update_status(problem_id, new_status) -> None
        # Updates problem status
        # Adds progress update entry
```

### 4. Collaboration Service (services/collaboration_service.py)

Handles volunteer/NGO participation and progress tracking.

```python
class CollaborationService:
    def claim_participation(problem_id, user_id, role) -> tuple[bool, str]
        # Records participation
        # Updates problem status to Coordinating
        # Returns (success, message)
    
    def add_progress_update(problem_id, user_id, update_text) -> tuple[bool, str]
        # Adds timestamped update
        # Notifies stakeholders (future enhancement)
        # Returns (success, message)
    
    def get_problem_timeline(problem_id) -> list[dict]
        # Retrieves chronological progress updates
```

### 5. Funding Service (services/funding_service.py)

Manages NGO proposals and CSR funding decisions.

```python
class FundingService:
    def create_proposal(ngo_id, problem_id, amount, description, resources, impact, timeline) -> tuple[bool, int | None, str]
        # Validates NGO role
        # Creates proposal record
        # Updates problem status to Fund Requested
        # Returns (success, proposal_id, message)
    
    def get_proposals_for_csr() -> list[dict]
        # Retrieves pending proposals with problem context
    
    def approve_funding(csr_id, proposal_id, amount) -> tuple[bool, str]
        # Creates funding record
        # Updates proposal status to Approved
        # Updates problem status to Funded
        # Returns (success, message)
    
    def reject_proposal(proposal_id) -> tuple[bool, str]
        # Updates proposal status to Rejected
        # Returns (success, message)
```

### 6. Speech Processor (ai_engine/speech_processor.py)

Converts speech audio to text using SpeechRecognition library.

```python
class SpeechProcessor:
    def __init__(self):
        # Initializes recognizer
    
    def process_audio(audio_file) -> tuple[bool, str | None, str]
        # Converts audio to text
        # Handles multiple audio formats
        # Returns (success, text, message)
    
    def record_from_microphone(duration=5) -> tuple[bool, str | None, str]
        # Records audio from microphone
        # Converts to text
        # Returns (success, text, message)
```

### 7. Translator (ai_engine/translator.py)

Detects language and translates to English using googletrans.

```python
class Translator:
    def __init__(self):
        # Initializes translator
    
    def detect_language(text) -> str
        # Detects source language
        # Returns language code
    
    def translate_to_english(text) -> tuple[bool, str | None, str, str]
        # Detects source language
        # Translates to English
        # Returns (success, translated_text, source_lang, message)
```

### 8. Plan Generator (ai_engine/plan_generator.py)

Generates structured collaboration plans using LLM or template-based approach.

```python
class PlanGenerator:
    def __init__(self, use_mock=False):
        # Initializes LLM client or mock mode
    
    def generate_plan(problem_text) -> dict
        # Analyzes problem
        # Extracts: problem_type, urgency, stakeholders, actions, dependencies
        # Generates: action_phases, suggested_roles, coordination_sequence, checkpoints
        # Returns structured plan dictionary
    
    def _call_llm(prompt) -> str
        # Calls OpenAI-compatible API
        # Returns LLM response
    
    def _generate_mock_plan(problem_text) -> dict
        # Template-based plan generation
        # Uses keyword matching for problem categorization
        # Returns structured plan dictionary
```

Plan structure:
```python
{
    "problem_type": str,           # e.g., "Infrastructure", "Health", "Education"
    "urgency": str,                # "Low", "Medium", "High", "Critical"
    "affected_stakeholders": list, # List of stakeholder groups
    "required_actions": list,      # List of action items
    "dependencies": list,          # List of dependencies
    "action_phases": [             # Ordered phases
        {
            "phase": str,
            "description": str,
            "suggested_actors": list
        }
    ],
    "suggested_roles": {           # Role recommendations
        "volunteers": list,
        "ngo": list,
        "csr": list
    },
    "coordination_sequence": list, # Step-by-step coordination
    "checkpoints": list            # Progress milestones
}
```

### 9. UI Components (ui/)

**auth_pages.py**
- `render_login()`: Login form with email/password
- `render_register()`: Registration form with role selection

**primary_pages.py**
- `render_submit_problem()`: Problem submission with text/voice input
- `render_my_reports()`: Dashboard showing user's submitted problems
- `render_problem_details(problem_id)`: Detailed view with timeline

**secondary_pages.py**
- `render_collaboration_dashboard()`: List of active problems with plans
- `render_volunteer_panel()`: Participation management
- `render_ngo_panel()`: NGO-specific features including proposal creation

**tertiary_pages.py**
- `render_csr_funding_panel()`: Proposal review and funding decisions

## Data Models

### User
```python
{
    "id": int,
    "name": str,
    "email": str,
    "password": str,        # Hashed
    "role": str,            # "Primary", "Secondary", "Tertiary"
    "subtype": str | None   # "Volunteer", "NGO" for Secondary users
}
```

### Problem
```python
{
    "id": int,
    "user_id": int,
    "original_text": str,
    "translated_text": str,
    "status": str,          # "Reported", "Coordinating", "Fund Requested", "Funded", "Resolved"
    "created_at": str       # ISO timestamp
}
```

### Collaboration Plan
```python
{
    "id": int,
    "problem_id": int,
    "plan_data": str        # JSON-serialized plan structure
}
```

### Participation
```python
{
    "id": int,
    "problem_id": int,
    "user_id": int,
    "role": str,            # "Volunteer", "NGO"
    "joined_at": str        # ISO timestamp
}
```

### Proposal
```python
{
    "id": int,
    "ngo_id": int,
    "problem_id": int,
    "amount": float,
    "description": str,
    "resources": str,
    "impact": str,
    "timeline": str,
    "status": str,          # "Pending", "Approved", "Rejected"
    "created_at": str       # ISO timestamp
}
```

### Funding
```python
{
    "id": int,
    "csr_id": int,
    "proposal_id": int,
    "amount": float,
    "approval_status": str, # "Approved", "Rejected"
    "created_at": str       # ISO timestamp
}
```

### Progress Update
```python
{
    "id": int,
    "problem_id": int,
    "user_id": int,
    "update_text": str,
    "timestamp": str        # ISO timestamp
}
```

## Correctness Properties


*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: User Registration Creates Valid Records

*For any* valid registration data (name, email, password, role, and subtype if Secondary), submitting the registration should create a user record in the database with all provided fields correctly stored.

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Duplicate Email Rejection

*For any* email address that already exists in the user database, attempting to register a new user with that email should fail and return an error.

**Validates: Requirements 1.4**

### Property 3: Authentication Success with Valid Credentials

*For any* registered user, providing the correct email and password should result in successful authentication and return the user's data.

**Validates: Requirements 1.5**

### Property 4: Authentication Failure with Invalid Credentials

*For any* authentication attempt with incorrect email or password, the authentication should fail and return an error.

**Validates: Requirements 1.6**

### Property 5: Speech-to-Text Conversion

*For any* valid audio input containing speech, the speech processor should produce a non-empty text transcription.

**Validates: Requirements 2.2**

### Property 6: Language Detection and Translation

*For any* non-English text input, the translator should detect the source language and produce an English translation.

**Validates: Requirements 2.3, 2.4**

### Property 7: Problem Submission Persistence

*For any* problem submission with original and translated text, the system should store both versions in the database linked to the submitting user.

**Validates: Requirements 2.6**

### Property 8: Error Handling for Speech and Translation Failures

*For any* speech recognition or translation operation that fails, the system should return an error status without crashing.

**Validates: Requirements 2.7**

### Property 9: AI Analysis Triggers on Problem Submission

*For any* problem submission, the system should invoke the AI engine to generate a collaboration plan.

**Validates: Requirements 3.1**

### Property 10: Collaboration Plan Structure Completeness

*For any* generated collaboration plan, the plan should contain all required fields: problem_type, urgency, affected_stakeholders, required_actions, dependencies, action_phases, suggested_roles, coordination_sequence, and checkpoints.

**Validates: Requirements 3.2, 3.3**

### Property 11: Collaboration Plan Persistence and Linkage

*For any* generated collaboration plan, the plan should be stored in the database and correctly linked to its problem report via problem_id.

**Validates: Requirements 3.4**

### Property 12: AI Fallback Mode Generates Valid Plans

*For any* problem text when the AI API is unavailable, the template-based fallback should still generate a collaboration plan with all required fields.

**Validates: Requirements 3.6**

### Property 13: User Problem Isolation

*For any* user querying their problems, the results should only include problems submitted by that user and no problems from other users.

**Validates: Requirements 4.1**

### Property 14: Problem Data Completeness

*For any* problem retrieved from the database, the record should include status, participant information, and progress updates.

**Validates: Requirements 4.2, 4.3, 4.4, 4.5**

### Property 15: Active Problems Include Collaboration Plans

*For any* active problem displayed to Secondary users, the problem should have an associated collaboration plan with all required sections.

**Validates: Requirements 5.1, 5.2, 5.3**

### Property 16: Participation Recording and Status Update

*For any* Secondary user claiming participation on a problem, the system should create a participation record and update the problem status to "Coordinating".

**Validates: Requirements 5.4**

### Property 17: Progress Update Persistence with Timestamps

*For any* progress update added by a participant, the update should be stored with the current timestamp and be retrievable by all stakeholders.

**Validates: Requirements 5.5, 5.6**

### Property 18: NGO-Only Proposal Creation Access

*For any* user with Secondary role and NGO subtype, the system should allow proposal creation, and for any user without NGO subtype, proposal creation should be denied.

**Validates: Requirements 6.1**

### Property 19: Proposal Data Validation and Completeness

*For any* proposal submission, the system should require and store all mandatory fields: problem_id, problem summary, required resources, funding amount, expected impact, and timeline.

**Validates: Requirements 6.2**

### Property 20: Proposal Creation Triggers Status Updates

*For any* new proposal created by an NGO, the system should set the proposal status to "Pending" and update the linked problem status to "Fund Requested".

**Validates: Requirements 6.3, 6.4**

### Property 21: Role-Based Proposal Visibility

*For any* NGO user querying their proposals, the results should only include proposals created by that NGO, and for any CSR user querying pending proposals, the results should include all proposals with "Pending" status.

**Validates: Requirements 6.5, 7.1**

### Property 22: Proposal Detail Completeness

*For any* proposal retrieved for CSR review, the data should include the full problem context, collaboration plan, NGO details, requested amount, expected impact, and timeline.

**Validates: Requirements 7.2, 7.3**

### Property 23: Funding Approval Cascading Updates

*For any* CSR user approving funding for a proposal, the system should create a funding record, update the proposal status to "Approved", and update the problem status to "Funded".

**Validates: Requirements 7.4, 7.5**

### Property 24: Proposal Rejection Updates Status

*For any* CSR user rejecting a proposal, the system should update the proposal status to "Rejected".

**Validates: Requirements 7.6**

### Property 25: Status Change Visibility

*For any* status change to a problem or proposal, subsequent queries should reflect the updated status immediately.

**Validates: Requirements 7.7, 8.2**

### Property 26: Status Transition Audit Trail

*For any* problem that progresses through workflow stages, the system should maintain a complete timeline of status transitions with timestamps and actor information.

**Validates: Requirements 8.3, 8.4**

### Property 27: Valid Status Transition Flow

*For any* problem status update, the new status should follow a valid transition in the workflow: Reported → Coordinating → Fund Requested → Funded → Resolved.

**Validates: Requirements 8.5**

### Property 28: Database Initialization Creates Required Schema

*For any* fresh database initialization, the system should create all required tables: users, problems, collaboration_plans, participation, proposals, funding, and progress_updates.

**Validates: Requirements 9.2, 9.3**

### Property 29: Referential Integrity Enforcement

*For any* attempt to create a record with an invalid foreign key reference (e.g., problem_id that doesn't exist), the database operation should fail.

**Validates: Requirements 9.4**

### Property 30: Graceful Database Error Handling

*For any* database operation that encounters an error, the system should handle the error without crashing and return an appropriate error status.

**Validates: Requirements 9.6**

### Property 31: Role-Based Navigation Access

*For any* user role, the navigation menu should only include pages appropriate for that role (e.g., CSR Funding Panel only for Tertiary users).

**Validates: Requirements 10.2**

### Property 32: Authentication-Based Access Control

*For any* unauthenticated user attempting to access protected pages, the system should block access and redirect to login.

**Validates: Requirements 10.4**

## Error Handling

### Speech and Translation Errors

- **Speech Recognition Failures**: When audio quality is poor or speech is unintelligible, the SpeechProcessor should return a clear error message and allow the user to retry or switch to text input.
- **Translation API Failures**: When the translation service is unavailable, the system should gracefully degrade by allowing English-only input or using the original text as-is with a warning.
- **Language Detection Failures**: When language cannot be detected, default to treating input as English and proceed with processing.

### AI Engine Errors

- **LLM API Unavailable**: When the OpenAI-compatible API is unreachable, automatically switch to template-based plan generation without user intervention.
- **Invalid LLM Response**: When the LLM returns malformed JSON or incomplete data, use template-based fallback and log the error.
- **Plan Generation Timeout**: If plan generation takes longer than 30 seconds, return a basic template plan and continue processing.

### Database Errors

- **Connection Failures**: If SQLite database cannot be opened, display clear error message and prevent further operations.
- **Constraint Violations**: When foreign key or unique constraints are violated, return specific error messages indicating the issue (e.g., "Email already exists").
- **Transaction Failures**: If a multi-step operation fails partway through, rollback changes and return the system to a consistent state.

### User Input Errors

- **Missing Required Fields**: Validate all required fields before submission and display specific error messages for each missing field.
- **Invalid Data Formats**: Validate email formats, numeric amounts, and other typed fields before processing.
- **Authorization Failures**: When users attempt actions they're not authorized for (e.g., non-NGO creating proposals), return clear permission denied messages.

### Workflow State Errors

- **Invalid Status Transitions**: Prevent status updates that violate the workflow (e.g., jumping from "Reported" to "Funded" without intermediate steps).
- **Orphaned Records**: Ensure all child records (proposals, participation) have valid parent records (problems, users).
- **Concurrent Modifications**: In this prototype, use simple last-write-wins for concurrent updates (production would need proper locking).

## Testing Strategy

### Dual Testing Approach

This system requires both unit tests and property-based tests to ensure comprehensive correctness:

- **Unit tests** verify specific examples, edge cases, and integration points between components
- **Property-based tests** verify universal properties across all inputs through randomized testing
- Together, they provide comprehensive coverage: unit tests catch concrete bugs, property tests verify general correctness

### Property-Based Testing

We will use **Hypothesis** (Python's property-based testing library) to implement the 32 correctness properties defined above. Each property test will:

- Run a minimum of 100 iterations with randomized inputs
- Be tagged with a comment referencing its design property number
- Tag format: `# Feature: collaboration-orchestration-platform, Property N: [property text]`
- Test one specific correctness property from the design document

**Example property test structure:**

```python
from hypothesis import given, strategies as st
import hypothesis

# Feature: collaboration-orchestration-platform, Property 1: User Registration Creates Valid Records
@given(
    name=st.text(min_size=1, max_size=100),
    email=st.emails(),
    password=st.text(min_size=8, max_size=100),
    role=st.sampled_from(["Primary", "Secondary", "Tertiary"]),
    subtype=st.one_of(st.none(), st.sampled_from(["Volunteer", "NGO"]))
)
@hypothesis.settings(max_examples=100)
def test_user_registration_creates_valid_records(name, email, password, role, subtype):
    # Test implementation
    pass
```

### Unit Testing

Unit tests will focus on:

1. **Service Layer Integration**
   - Test that AuthService correctly integrates with database queries
   - Test that ProblemService correctly triggers AI engine
   - Test that FundingService correctly updates cascading statuses

2. **Edge Cases**
   - Empty or whitespace-only inputs
   - Maximum length inputs
   - Special characters in text fields
   - Boundary values for numeric fields (zero, negative, very large amounts)

3. **Error Conditions**
   - Database connection failures
   - API timeouts
   - Invalid file formats for audio
   - Malformed JSON in stored plans

4. **Workflow Scenarios**
   - Complete end-to-end workflow: problem → participation → proposal → funding → resolution
   - Multiple volunteers claiming same problem
   - Multiple proposals for same problem
   - Proposal rejection and resubmission

5. **Data Model Validation**
   - Foreign key constraints
   - Unique constraints (email uniqueness)
   - Required field validation
   - Data type validation

### Testing Configuration

- **Test Framework**: pytest for both unit and property tests
- **Property Testing Library**: Hypothesis
- **Test Database**: In-memory SQLite for fast test execution
- **Mock Objects**: Mock LLM API calls for deterministic testing
- **Coverage Target**: Aim for 80%+ code coverage across services and AI engine

### Test Organization

```
tests/
├── unit/
│   ├── test_auth_service.py
│   ├── test_problem_service.py
│   ├── test_collaboration_service.py
│   ├── test_funding_service.py
│   ├── test_speech_processor.py
│   ├── test_translator.py
│   └── test_plan_generator.py
├── property/
│   ├── test_properties_auth.py          # Properties 1-4
│   ├── test_properties_speech.py        # Properties 5-8
│   ├── test_properties_ai.py            # Properties 9-12
│   ├── test_properties_problems.py      # Properties 13-17
│   ├── test_properties_funding.py       # Properties 18-25
│   ├── test_properties_workflow.py      # Properties 26-27
│   └── test_properties_infrastructure.py # Properties 28-32
└── integration/
    ├── test_end_to_end_workflow.py
    └── test_database_integration.py
```

### Manual Testing Checklist

Since this is a UI-heavy prototype, manual testing is essential:

1. **User Registration Flow**
   - Register as each user type
   - Verify role-specific UI elements appear
   - Test duplicate email rejection

2. **Problem Submission Flow**
   - Submit text-based problem
   - Submit voice-based problem (if microphone available)
   - Verify translation works for non-English input
   - Verify collaboration plan appears

3. **Volunteer Participation Flow**
   - View collaboration dashboard
   - Claim participation on a problem
   - Add progress updates
   - Verify updates appear in timeline

4. **NGO Proposal Flow**
   - Create funding proposal
   - Verify proposal appears in CSR panel
   - Verify problem status updates

5. **CSR Funding Flow**
   - Review proposals
   - Approve funding
   - Verify status cascades to problem
   - Reject proposal and verify status

6. **Cross-Role Visibility**
   - Verify Primary users see their problem updates
   - Verify all stakeholders see status changes
   - Verify timeline shows all activities

### Performance Considerations

While not a primary focus for this prototype, basic performance testing should verify:

- Database queries complete in < 100ms for typical data volumes (< 1000 records)
- AI plan generation completes in < 5 seconds (or falls back to template)
- Speech-to-text processing completes in < 10 seconds for typical audio clips
- UI pages load in < 2 seconds

### Test Data Generation

For property-based tests, Hypothesis will generate:
- Random user data (names, emails, roles)
- Random problem descriptions (various lengths and languages)
- Random amounts for funding proposals
- Random timestamps for progress updates
- Random status transitions

For unit tests, use fixtures with:
- Typical problem descriptions
- Edge case inputs (empty, very long, special characters)
- Multiple user personas (primary, volunteer, NGO, CSR)
- Complete workflow scenarios
