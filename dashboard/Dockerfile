
FROM python:3.12-slim

WORKDIR /app

# Installer GitHub CLI
RUN apt-get update && apt-get install -y curl ca-certificates \
    && mkdir -p -m 755 /etc/apt/keyrings \
    && curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg \
       -o /etc/apt/keyrings/githubcli-archive-keyring.gpg \
    && chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
       > /etc/apt/sources.list.d/github-cli.list \
    && apt-get update \
    && apt-get install -y gh \
    && rm -rf /var/lib/apt/lists/*

COPY dashboard/collect.py /app/collect.py

# Lancer la collecte toutes les 30 secondes
CMD ["sh", "-c", "while true; do python /app/collect.py; sleep 30; done"]
