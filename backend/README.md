# AI Story Co-Creation Backend

FastAPI backend for age-adaptive and ethically constrained narrative generation.

## Model Routing and Fallback

- Primary writer/revisor models can be set to Trinity (for example `arcee-ai/trinity-large-preview:free`).
- If a Trinity request exceeds the configured timeout, the provider automatically falls back to Venice.
- Fallback applies at the provider `complete()` level, so it covers outline, scene, and revision generation when the selected model is Trinity.

### Fallback environment variables

```env
WRITER_MODEL=arcee-ai/trinity-large-preview:free
REVISOR_MODEL=arcee-ai/trinity-large-preview:free
VENICE_FALLBACK_MODEL=venice/venice-uncensored
TRINITY_FALLBACK_TIMEOUT_SECONDS=20
VENICE_API_KEY=your-venice-key
```

## Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   copy .env.example .env
   ```
   
  Edit `.env` and add your provider keys/models:
   ```
  OPENROUTER_API_KEY=sk-or-v1-...
  VENICE_API_KEY=...
  WRITER_MODEL=arcee-ai/trinity-large-preview:free
  REVISOR_MODEL=arcee-ai/trinity-large-preview:free
  ADULT_MODEL=venice/venice-uncensored
  VENICE_FALLBACK_MODEL=venice/venice-uncensored
  TRINITY_FALLBACK_TIMEOUT_SECONDS=20
   ```

4. **Run the server:**
   ```bash
   python -m app.main
   ```
   
   Or with uvicorn directly:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

## API Endpoints

- `GET /health` - Health check
- `POST /generate/outline` - Generate story outline
- `POST /generate/scene` - Generate scene
- `POST /revise/scene` - Revise scene

## Testing

Visit `http://localhost:8000/docs` for interactive API documentation.
