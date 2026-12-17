# DataShield AI
[![Tests](https://github.com/Rush1009/DataShield-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/Rush1009/DataShield-AI/actions/workflows/tests.yml)
[![Docker CI](https://github.com/Rush1009/DataShield-AI/actions/workflows/containers.yml/badge.svg)](https://github.com/Rush1009/DataShield-AI/actions/workflows/containers.yml)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Azure](https://img.shields.io/badge/Azure-0078D4?logoColor=white)

[![Python Tests](https://github.com/Rush1009/DataShield-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/Rush1009/DataShield-AI/actions/workflows/tests.yml)
[![Container CI](https://github.com/Rush1009/DataShield-AI/actions/workflows/containers.yml/badge.svg)](https://github.com/Rush1009/DataShield-AI/actions/workflows/containers.yml)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Azure](https://img.shields.io/badge/Microsoft_Azure-0078D4?logoColor=white)

> AI-assisted sensitive data detection and masking platform supporting
> structured and unstructured data, containerized deployment and
> automated testing.

## 🚀 Data Engineering Pipeline

```mermaid
flowchart TD
    A["📂 TXT • CSV • JSON • Excel • PDF"]
    B["Data Ingestion"]
    C["Parsing and Validation"]
    D["PII Detection Engine"]
    E["Regex Detection"]
    F["NLP Name Recognition"]
    G["Luhn Validation"]
    H["Sensitive Data Masking"]
    I["📄 Masked Output"]
    J["📊 JSON Report"]

    A --> B --> C --> D
    D --> E & F & G
    E & F & G --> H
    H --> I & J

    style A fill:#2563eb,color:#fff
    style B fill:#0284c7,color:#fff
    style C fill:#0891b2,color:#fff
    style D fill:#7c3aed,color:#fff
    style E fill:#c2410c,color:#fff
    style F fill:#c2410c,color:#fff
    style G fill:#c2410c,color:#fff
    style H fill:#9333ea,color:#fff
    style I fill:#15803d,color:#fff
    style J fill:#15803d,color:#fff
```
## Run (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -v
.venv\Scripts\python -m streamlit run app.py
```

## Limitations

Only common email formats, Indian mobile numbers and US-style phone numbers
are detected. Other 10-digit IDs may be masked by mistake. 
Name masking is experimental: it can miss names and mask ordinary words.
Disguised emails are not masked.
## Local masking API

Run `python -m uvicorn api:app --host 127.0.0.1 --port 8000` with the project environment active.
Open http://127.0.0.1:8000/docs for interactive Swagger examples. Use synthetic data.
This learning API has no authentication. Keep it local and review output before sharing.

- GET /health returns service status.
- POST /mask/text accepts `{"text":"Email alex@example.com","mask_names":false}` (1 to 100,000 characters).
- POST /mask/json accepts `{"data":[{"name":"Alex Smith","email":"alex@example.com"}],"mask_names":true}`.

Both return `masked` and per-category `counts`. Optional name masking defaults to false.
Text uses experimental name recognition. JSON uses recognized name fields and leaves keys unchanged.
Invalid request bodies return HTTP 422 without repeating the input.

## Mask a file locally

In Swagger UI, expand POST /mask/file, select Try it out, choose a synthetic
file and set mask_names if needed. The response downloads as masked.txt,
masked.csv, masked.xlsx or masked.json. X-Masked-Count reports replacements.

    curl.exe -f -F "file=@customer_test.csv" -F "mask_names=true" http://127.0.0.1:8000/mask/file -o masked.csv

TXT, CSV and JSON use UTF-8. PDF returns extracted text only, with no OCR or
redaction of the source document. XLSX exports data only and may lose formulas,
charts and formatting. Review headers, worksheet names and JSON keys before sharing.
Name masking defaults to off and uses recognized fields for structured files.

Use small, trusted samples locally. The handler checks the 5 MiB file limit
after multipart parsing. XLSX entries are limited to 25 MiB in total declared
expanded size. These checks do not bound overall request or parser memory.
Errors include 413 for oversized files, 415 for unsupported extensions and
422 for invalid forms or unreadable input.

## Run both services with Docker Compose

Use Docker with Linux containers and Compose v2. From the repository root run:

    docker compose build api
    docker compose up --no-build --wait

The API and UI share one image and run independently as an unprivileged user.
Open [Streamlit](http://127.0.0.1:8501) and [Swagger UI](http://127.0.0.1:8000/docs).
Stop existing servers on those ports first. Use synthetic data and keep these
unauthenticated services on localhost. Only listed application modules and
requirements are sent as build inputs. Add future modules to .dockerignore.

Check status with: docker compose ps

View startup errors with: docker compose logs --tail 80

Stop both services with: docker compose down

## Prepare for Azure locally

With Azure CLI and Docker Compose installed, run these commands in PowerShell
from the repository root. The first checks tool availability, the shared image,
loopback ports and health probe URLs without starting containers.

    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\check-azure-prereqs.ps1 -ConfigOnly
    docker compose up --build -d --wait
    powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\check-azure-prereqs.ps1

The full check calls both local health endpoints and verifies a synthetic email
replacement. Neither check signs into Azure or provisions resources. They do
not verify cloud permissions or a deployed service.

### Proposed Container Apps layout

Publish one tested image to Azure Container Registry with a Git commit tag.
Record its digest and use the same digest for two separate apps.

| App | Startup | Target port | HTTP health path |
| --- | --- | --- | --- |
| API | Dockerfile default | 8000 | /health |
| UI | Streamlit command from compose.yaml | 8501 | /_stcore/health |

Keep ingress internal during evaluation. Plan managed identity for registry
pulls. Before any public access, require authentication, review request limits
and check logs for sensitive data. Use synthetic samples for smoke tests.
Confirm the subscription, region, budget and cleanup plan before deployment.

## Azure Container Registry

DataShield AI supports publishing Docker images to Azure Container Registry (ACR).

### Prerequisites

- Docker Desktop
- Azure CLI
- Azure subscription
- An existing Azure Container Registry

### Authenticate

```powershell
az login
$ACR_NAME = "<your-registry-name>"
az acr login --name $ACR_NAME
```

### Retrieve the registry login server

```powershell
$LOGIN_SERVER = az acr show --name $ACR_NAME --query loginServer -o tsv
```

### Tag and push the Docker image

```powershell
$IMAGE = "$LOGIN_SERVER/datashield-ai:v1.0.0"
docker tag datashield-ai:local $IMAGE
docker push $IMAGE
```

### Verify the uploaded image

```powershell
az acr repository show-tags --name $ACR_NAME --repository datashield-ai -o table
```

### Security

- Keep registry administrator credentials disabled.
- Never commit Azure credentials.
- Use managed identities for future deployments.

## Azure Cloud Deployment

DataShield AI is deployed on Azure Container Apps in Central India.

### Architecture

```mermaid
flowchart TD
    A[Docker Image] --> B[Azure Container Registry]
    B --> C[FastAPI Container App]
    B --> D[Streamlit Container App]
    C --> E[PII Masking Engine]
    D --> E
    E --> F[Masked Data]
    E --> G[JSON Processing Report]
```

### Infrastructure

| Component | Technology |
|---|---|
| Cloud Provider | Microsoft Azure |
| Region | Central India |
| Container Registry | Azure Container Registry |
| Hosting | Azure Container Apps |
| Backend | FastAPI |
| Frontend | Streamlit |
| Containerization | Docker |
| Network Access | Internal ingress |
| Continuous Integration | GitHub Actions |

### Deployment Validation

- Container image published to Azure Container Registry
- FastAPI and Streamlit container apps created
- Streamlit health endpoint verified
- 62 automated tests passed locally

### Security and Privacy

- Internal application ingress
- Synthetic data for validation
- PII masking before output generation
- No registry credentials stored in source code

### Running Automated Tests

```bash
python -m pytest -q
```