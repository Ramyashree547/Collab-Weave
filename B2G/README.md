# Collaboration Orchestration Platform

An AI-assisted platform that demonstrates emergent coordination between three stakeholder sectors: Primary Users (need reporters), Secondary Users (volunteers/NGOs), and Tertiary Users (CSR/companies). The system transforms unstructured community problems into structured multi-stakeholder collaboration workflows using AI-generated guidance plans.

## Features

- **Multi-stakeholder coordination**: Connect problem reporters, volunteers, NGOs, and CSR representatives
- **Speech-to-text and translation**: Submit problems using voice in any language
- **AI-generated collaboration plans**: Automatically structure problems into actionable coordination workflows
- **Real-time status tracking**: Monitor problem resolution progress across all stakeholders
- **Funding workflow**: NGOs create proposals, CSR representatives approve funding
- **Progress timeline**: Complete audit trail of all activities and status changes

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Microphone (optional, for voice input)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Initialize the database:
```bash
python init_db.py
```

## Running the Application

Start the Streamlit application:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Usage

### First Time Setup

1. Register a new account by selecting your role:
   - **Primary User**: Report community problems
   - **Secondary User**: Volunteer or NGO member who helps resolve problems
   - **Tertiary User**: CSR representative who provides funding

2. For Secondary Users, select your subtype:
   - **Volunteer**: Individual contributor
   - **NGO**: Organization representative (can create funding proposals)

### Primary User Workflow

1. Navigate to "Submit Problem"
2. Enter your problem description (text or voice)
3. Confirm the translation if using non-English input
4. View the AI-generated collaboration plan
5. Track progress in "My Reports"

### Secondary User Workflow

**Volunteers:**
1. Browse active problems in "Collaboration Dashboard"
2. Review AI-generated collaboration plans
3. Claim participation on problems you want to help with
4. Add progress updates as you work

**NGOs:**
1. Follow the volunteer workflow above, plus:
2. Navigate to "NGO Panel"
3. Create funding proposals for problems requiring resources
4. Track proposal status

### Tertiary User Workflow

1. Navigate to "CSR Funding Panel"
2. Review pending NGO proposals
3. View full problem context and collaboration plans
4. Approve or reject funding requests
5. Track funded projects

## Project Structure

```
collaboration-platform/
├── app.py                    # Main Streamlit application
├── init_db.py               # Database initialization script
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── database/               # Database layer
│   ├── schema.py          # Table definitions
│   └── queries.py         # Database operations
├── services/              # Business logic layer
│   ├── auth_service.py    # Authentication
│   ├── problem_service.py # Problem management
│   ├── collaboration_service.py # Participation tracking
│   └── funding_service.py # Proposals and funding
├── ai_engine/            # AI components
│   ├── speech_processor.py # Speech-to-text
│   ├── translator.py      # Language translation
│   └── plan_generator.py  # Collaboration plan generation
└── ui/                   # UI components
    ├── auth_pages.py     # Login/registration
    ├── primary_pages.py  # Problem submission and tracking
    ├── secondary_pages.py # Volunteer/NGO dashboards
    └── tertiary_pages.py # CSR funding panel
```

## Configuration

### AI Engine

By default, the AI engine uses template-based plan generation (mock mode). To use OpenAI API:

1. Set the `OPENAI_API_KEY` environment variable:
```bash
export OPENAI_API_KEY=your_api_key_here
```

2. The system will automatically use the LLM when available

### Speech Recognition

The system uses Google's free speech recognition API. For production use, consider:
- Google Cloud Speech-to-Text API
- Azure Speech Services
- AWS Transcribe

## Troubleshooting

### Database Issues

If you encounter database errors:
```bash
# Delete the existing database
rm collaboration_platform.db

# Reinitialize
python init_db.py
```

### Speech Recognition Not Working

- Ensure your microphone is connected and working
- Check microphone permissions in your OS settings
- Try using text input instead

### Translation Errors

- The system uses the free googletrans library which may have rate limits
- If translation fails, the system will use the original text
- For production, consider Google Cloud Translation API

### Port Already in Use

If port 8501 is already in use:
```bash
streamlit run app.py --server.port 8502
```

## Testing

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run only property tests
pytest tests/property/

# Run only unit tests
pytest tests/unit/
```

## Development

This is a prototype designed for local demonstration. For production deployment, consider:

- Proper authentication and session management
- Database migration to PostgreSQL or similar
- API rate limiting and error handling
- Secure credential storage
- HTTPS and security hardening
- Scalable deployment infrastructure

## License

This is a prototype for demonstration purposes.

## Support

For issues or questions, please refer to the design and requirements documentation in `.kiro/specs/collaboration-orchestration-platform/`
