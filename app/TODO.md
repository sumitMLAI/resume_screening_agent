# TODO - Project Analyser Agent Improvements

## Goal: Increase scores when Project Analyser agent provides results

### Tasks:

1. [x] Improve Project Relevance Prompt in `config/templates.py`
   - Add more detailed evaluation criteria
   - Include scoring guidelines for different scenarios
   - Add fallback guidance when project details are scarce

2. [x] Add Better Fallback Scoring in `agents/nodes.py`
   - Instead of returning 0.0 when parsing fails, calculate a default score based on skill match score
   - If skill match score is high, assume candidate has relevant projects

3. [x] Update Project Relevance Agent in `agents/children/project_relevance_agent.py`
   - Add smarter fallback logic
   - Consider skill matching results more thoroughly

4. [x] Test the changes

---
## Progress:
- [x] Task 1: Improve Project Relevance Prompt
- [x] Task 2: Add Better Fallback Scoring
- [x] Task 3: Update Project Relevance Agent
- [x] Task 4: Test the changes (pytest tests added)

## Test Files Added:
- `tests/__init__.py` - Package initialization
- `tests/conftest.py` - Pytest fixtures and sample data
- `tests/pytest.ini` - Pytest configuration
- `tests/test_grok_client.py` - Groq client tests
- `tests/test_schemas.py` - Pydantic schema tests
- `tests/test_shared_state.py` - Shared state tests
- `tests/test_child_agents.py` - Child agent tests
- `tests/test_parent_agent.py` - Parent agent tests
- `tests/test_integration.py` - Integration tests

