FROM python:3.12-slim
WORKDIR /app
COPY demo-2-plan-finder/ ./demo-2-plan-finder/
COPY data/ ./data/
WORKDIR /app/demo-2-plan-finder
RUN pip install --no-cache-dir -e .

# Run as an unprivileged user, never root (OWASP A05, SD-8). Code and data stay read-only to it;
# it can write only the event log in /tmp.
RUN useradd --create-home --uid 10001 planfinder
USER planfinder

ENV HOST=0.0.0.0 PORT=8000 PLAN_FINDER_LOG=/tmp/events.jsonl
EXPOSE 8000
CMD ["python", "-m", "plan_finder.server", "--http"]
