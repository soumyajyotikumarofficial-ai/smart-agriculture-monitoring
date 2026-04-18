<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Smart Agriculture Monitoring System - Copilot Instructions

## Project Overview

This is a complete Smart Agriculture Monitoring System with:
- **FastAPI backend** for ML-based disease detection and sensor analysis
- **React dashboard** for interactive monitoring
- **Streamlit app** for rapid data visualization
- **Real-time alerts** for plant health issues

## Development Guidelines

### Backend Development (FastAPI)
- Location: `backend/`
- Key files: `app/main.py`, `app/services/`, `app/routes/`
- Always maintain async patterns where possible
- Use Pydantic schemas for validation
- Services should be independent and testable

### Frontend Development (React)
- Location: `frontend-react/`
- Use functional components with hooks
- CSS modules or inline styles
- API calls via Axios with error handling
- Responsive design with mobile support

### Streamlit Development
- Location: `frontend-streamlit/`
- Use caching with `@st.cache_data` appropriately
- Keep external API calls minimal
- Organize pages logically

## File Structure Rules

```
Each major component should have:
- Component folder with index files
- Standalone CSS for styling  
- Clear separation of concerns
- Proper error handling
```

## Testing & Quality

- Add unit tests in `tests/` directory
- Use pytest for backend tests
- Ensure API documentation is current
- Validate all user inputs

## API Development Standards

- RESTful endpoints with clear naming
- Proper HTTP status codes
- Comprehensive error messages
- API documentation in docstrings

## Before Committing

- Run backend server successfully
- Test API endpoints with sample data
- Verify React app builds without errors
- Check Streamlit app runs smoothly
- Update SETUP.md if adding new features
