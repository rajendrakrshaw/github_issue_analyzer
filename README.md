# GitHub Issue Analyzer (Docker + Ollama Edition)

A robust backend service to fetch, cache, and analyze GitHub issues using a **local LLM (Ollama)** running in Docker.

## Project Structure
```
github_issue_analyzer/
├── server/                 # FastAPI Backend
│   ├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── ...
├── nginx/                  # Nginx Configuration
│   └── nginx.conf
├── llm/                    # LLM Data (Placeholder)
├── docker-compose.yml      # Orchestration
└── README.md
```

## Setup & Run

### 1. Prerequisites
*   Docker & Docker Compose installed.

### 2. Start the Stack
Run the following command to build and start all services:
```bash
docker-compose up --build -d
```

### 3. Pull the LLM Model (One-time setup)
Since Ollama starts empty, you need to pull the model you want to use. 
**Recommendation:** Use `tinyllama` for fast CPU inference, or `mistral` for better quality (but slower).

```bash
# For speed (Recommended for testing):
docker exec issue_analyzer_ollama ollama pull tinyllama

# OR for quality:
docker exec issue_analyzer_ollama ollama pull mistral
```

### 4. Access the API
The API is now accessible via Nginx on port 80:
*   **Base URL:** `http://localhost`
*   **Docs:** `http://localhost/docs`

## Endpoints

### 1. `POST /scan`
Fetches all open issues from a GitHub repository and caches them locally.

**Request:**
```json
{
  "repo": "fastapi/fastapi"
}
```

### 2. `POST /analyze`
Analyzes the cached issues using the local Ollama model.

**Request:**
```json
{
  "repo": "fastapi/fastapi",
  "prompt": "What are the most common bug reports?"
}
```

## Configuration
You can change the model in `docker-compose.yml`. Make sure it matches the model you pulled in Step 3.
```yaml
environment:
  - OLLAMA_MODEL=tinyllama  # or mistral, llama3, etc.
```

## Troubleshooting

### 1. "ReadTimeout" or Slow Responses
Running LLMs on CPU can be slow. 
*   **Fix:** Switch to `tinyllama` (see Step 3 & Configuration).
*   **Fix:** The backend timeout is set to 300s (5 minutes). If it still times out, try analyzing fewer issues or a smaller repo.

### 2. "Model not found"
*   **Fix:** Ensure you ran the `docker exec ... ollama pull <model_name>` command.
*   **Fix:** Check that `OLLAMA_MODEL` in `docker-compose.yml` matches the pulled model name.

## Performance Optimizations
To ensure smooth operation on local hardware (CPU inference), the following limits are applied in `server/app/services/llm.py`:
*   **Max Issues:** Analyzes only the top 10 issues to prevent context overflow.
*   **Character Limit:** Truncates issue bodies to 200 characters to reduce token usage.
*   **Output Limit:** Caps the LLM response to 300 tokens.
*   **Timeout:** Extended HTTP timeout (300s) to accommodate slower inference speeds.

## Design Decisions

### Why SQLite?
For this project, **SQLite** was chosen as the storage solution for several reasons:
1.  **Simplicity:** It requires zero configuration and no separate database server process, keeping the Docker footprint small.
2.  **Persistence:** The database is a single file (`issues.db`), which is easily persisted using a Docker volume.
3.  **Efficiency:** For a single-user application caching text data, SQLite offers excellent read/write performance without the overhead of PostgreSQL or MySQL.
4.  **Portability:** The entire database state is contained in one file, making it easy to backup or reset.

## Development Prompts
Below is a log of the key prompts used to build this system, demonstrating the AI-assisted development process.

### 1. Architecture & Setup
> "What is a recommended directory structure for a FastAPI application to keep services and configuration modular?"
> "How can I implement a caching layer using SQLite for storing GitHub issues?"

### 2. Dockerization
> "Ollama mistral is taking too much time, what are the other model options to run free inside the conntainer?"

### 3. Debugging & Fixes
> "Nginx is failing with 'host not found' when trying to proxy to the backend. How do I fix DNS resolution in Docker?"
> "I'm getting a 'ReadTimeout' when calling the Ollama API. How can I increase the timeout in `httpx`?"

### 4. The Final LLM Prompt
The actual prompt constructed in `server/app/services/llm.py` to guide the model:
```text
Analyze the following GitHub issues.

Issues:
{issues_text}

User request:
{prompt}
```

