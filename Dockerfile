# Docker image za RAG asistenta (završni projekat).
# Izgradnja:  docker build -t rag-asistent .
# Pokretanje: docker run -p 8000:8000 rag-asistent
# Sa Claude agentom: docker run -p 8000:8000 -e NP_GENERATOR=claude -e ANTHROPIC_API_KEY=... rag-asistent
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Prvo samo zavisnosti: Docker ih kešira dok se requirements.txt ne promijeni.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY asistent/ asistent/

# Korisnik bez administratorskih ovlašćenja (bezbjednost kontejnera).
RUN useradd --create-home asistent
USER asistent

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "asistent.api:app", "--host", "0.0.0.0", "--port", "8000"]
