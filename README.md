# ConnectSharepointToRAG

This repo mirrors the lightweight **LLMRAGtesting** structure, and contains a working notebook + script
to sync **SharePoint (Microsoft Graph)** documents into **S3** for downstream RAG ingestion.

## Repo layout

- `ConnectSharepointToRAG.ipynb` — notebook you were working in
- `scripts/sharepoint_to_s3.py` — CLI script to upload SharePoint docs to S3
- `connect_sharepoint_rag/` — reusable helpers (Graph auth, paging, S3 keying)
- `data/` — local scratch (ignored by git)
- `requirements.txt`, `Dockerfile`

## Setup

Create a virtualenv and install deps:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env` (example):

```bash
cat > .env << 'EOF'
# Azure / Graph
AZURE_TENANT_ID=...
OFFICE365_CLIENT_ID=...
OFFICE365_CLIENT_SECRET=...

# SharePoint target
SP_HOSTNAME=cpsps.sharepoint.com
SP_SITE_PATH=/sites/CPSITDepartment
SP_DRIVE_NAME=Documents

# AWS / S3
AWS_DEFAULT_REGION=us-east-1
S3_BUCKET=aletheia-ingress-z0487
S3_PREFIX=documents/sharepoint
EOF
```

## Run upload

```bash
python scripts/sharepoint_to_s3.py
```

S3 keys will look like:

```
documents/sharepoint/<SITE>/<DRIVE>/<folders>/<file>
```

Example:

```
documents/sharepoint/CPSITDepartment/Documents/Security/Policy.docx
```

## llmrag_eval module

This repo includes `llmrag_eval/` (like your LLMRAGtesting layout) with minimal RAG eval helpers.

Example:

```bash
python -m llmrag_eval.main --jsonl path/to/output.jsonl --show-failures
```
