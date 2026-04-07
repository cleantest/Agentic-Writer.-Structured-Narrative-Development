# AI Story Co-Creation Backend

FastAPI backend for age-adaptive and ethically constrained narrative generation.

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
   
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-key-here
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
