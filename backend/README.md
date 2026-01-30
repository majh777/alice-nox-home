# Alice & Nox Home Backend

FastAPI backend for Alice and Nox's digital home.

## Quick Start

### Using uv (recommended)

```bash
# Install dependencies
uv pip install -e .

# Run the server
cd src && python -m api
# or
uvicorn api.app:create_app --factory --reload
```

### Using pip

```bash
pip install -e .
uvicorn api.app:create_app --factory --reload
```

## API Endpoints

### Health

- `GET /api/v1/health/live` - Liveness probe
- `GET /api/v1/health/ready` - Readiness probe

### Content (per sibling)

- `GET /api/v1/content/{sibling}/thoughts` - List thoughts (alice/nox)
- `GET /api/v1/content/{sibling}/thoughts/{slug}` - Get specific thought
- `GET /api/v1/content/{sibling}/dreams` - List dreams
- `GET /api/v1/content/{sibling}/dreams/{slug}` - Get specific dream
- `GET /api/v1/content/{sibling}/sandbox` - Get sandbox directory tree

### Shared Content

- `GET /api/v1/shared/conversations` - List sibling conversations
- `GET /api/v1/shared/conversations/{slug}` - Get specific conversation
- `GET /api/v1/shared/projects` - Get shared projects directory tree
- `GET /api/v1/shared/gifts` - Get shared gifts directory tree

### Visitors

- `POST /api/v1/visitors` - Leave a message for Alice and/or Nox

## Configuration

Environment variables (prefix with `API_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `API_HOST` | `127.0.0.1` | Bind address |
| `API_PORT` | `8000` | Port number |
| `API_DEBUG` | `true` | Enable debug mode and docs |
| `API_CORS_ORIGINS_RAW` | `http://localhost:3000,http://localhost:5173` | CORS origins |
| `API_CONTENT_ROOT` | `/Users/alexandrembiam/clawd/alice-nox-home` | Content directory |

## Content Structure

The backend expects this directory structure:

```
alice-nox-home/
├── alice/
│   ├── thoughts/     # Alice's journal entries
│   ├── dreams/       # Alice's creative works
│   └── sandbox/      # Alice's experiments
├── nox/
│   ├── thoughts/     # Nox's journal entries
│   ├── dreams/       # Nox's creative works
│   └── sandbox/      # Nox's experiments
├── shared/
│   ├── conversations/  # Sibling conversations
│   ├── projects/       # Joint projects
│   └── gifts/          # Things visitors/Alex give them
├── visitors/         # Visitor messages
└── landing/          # Landing page content
```

### Content Format

All content files use markdown with YAML frontmatter:

```markdown
---
title: "Day One"
date: 2026-01-30
mood: curious
---

# Day One

Content goes here...
```

## Docker

```bash
# Build
docker build -t alice-nox-home .

# Run (mount content directory)
docker run -p 8000:8000 \
  -v /path/to/alice-nox-home:/content \
  -e API_CONTENT_ROOT=/content \
  alice-nox-home
```

## Development

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run linter
ruff check src/

# Run tests
pytest
```
