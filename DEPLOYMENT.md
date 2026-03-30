# Deployment Guide for Microsoft Copilot Studio

This guide explains how to deploy the RAG PDF Extractor to Microsoft Copilot Studio.

## Architecture Overview

```
Copilot Studio → Custom Connector → Azure Container Instance → FastAPI App → PyMuPDF
```

## Prerequisites

- Azure subscription
- Microsoft Copilot Studio environment
- Docker (for local testing)

## Step 1: Containerize the Application

### Build Docker Image

```bash
# Build the Docker image
docker build -t rag-pdf-extractor:latest .

# Test locally
docker run -p 8000:8000 rag-pdf-extractor:latest
```

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# Test with a PDF file
curl -X POST "http://localhost:8000/extract" \
     -F "file=@sample.pdf" \
     -F "format_type=detailed"
```

## Step 2: Deploy to Azure Container Instances

### Using Azure CLI

```bash
# Login to Azure
az login

# Create resource group
az group create --name rag-pdf-rg --location eastus

# Create container registry
az acr create --resource-group rag-pdf-rg --name myragpdfregistry --sku Basic

# Build and push image
az acr build --registry myragpdfregistry --image rag-pdf-extractor:latest .

# Deploy to Container Instances
az container create \
  --resource-group rag-pdf-rg \
  --name rag-pdf-extractor \
  --image myragpdfregistry.azurecr.io/rag-pdf-extractor:latest \
  --cpu 1 \
  --memory 1.5 \
  --registry-login-server myragpdfregistry.azurecr.io \
  --registry-username $(az acr credential show --name myragpdfregistry --query username -o tsv) \
  --registry-password $(az acr credential show --name myragpdfregistry --query passwords[0].value -o tsv) \
  --ports 80 \
  --dns-name-label rag-pdf-extractor-$(date +%s) \
  --environment-variables PYTHONUNBUFFERED=1
```

### Get the Public URL

```bash
az container show \
  --resource-group rag-pdf-rg \
  --name rag-pdf-extractor \
  --query ipAddress.fqdn
```

## Step 3: Create Custom Connector in Copilot Studio

### 3.1 Create OpenAPI Definition

Create a file named `openapi.yaml`:

```yaml
openapi: 3.0.1
info:
  title: RAG PDF Extractor
  description: Extract structured data from PDFs for RAG applications
  version: 1.0.0
servers:
  - url: https://your-container-url
paths:
  /extract:
    post:
      summary: Extract data from PDF
      operationId: extractPdf
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                file:
                  type: string
                  format: binary
                  description: PDF file to extract
                format_type:
                  type: string
                  enum: [detailed, simple, chunked]
                  default: detailed
                chunk_size:
                  type: integer
                  default: 1000
      responses:
        '200':
          description: Successful extraction
          content:
            application/json:
              schema:
                type: object
        '400':
          description: Bad request
        '500':
          description: Server error
```

### 3.2 Create Custom Connector

1. Go to [Microsoft Copilot Studio](https://copilotstudio.microsoft.com)
2. Navigate to your copilot project
3. Go to **Settings** → **Custom connectors**
4. Click **+ New custom connector**
5. Choose **Create from blank**
6. Upload your `openapi.yaml` file
7. Configure authentication (if needed)
8. Test the connector

## Step 4: Use in Copilot Actions

### Create a Topic with PDF Processing

```yaml
# In Copilot Studio Topic editor
kind: AdaptiveDialog
beginDialog:
  kind: OnRecognizedIntent
  intent:
    text: Extract PDF data
    entities: []

  actions:
    - kind: SendActivity
      activity: "Please upload your PDF file."

    - kind: SetProperty
      property: dialog.pdfUploaded
      value: true

    - kind: HttpRequest
      url: https://your-connector-url/extract
      method: POST
      headers:
        Content-Type: multipart/form-data
      body:
        file: =dialog.uploadedFile
        format_type: detailed

    - kind: SetProperty
      property: dialog.extractedData
      value: =turn.activity.value

    - kind: SendActivity
      activity: "PDF processed successfully! Here's the extracted data: ${dialog.extractedData}"
```

## Step 5: Security Considerations

### API Authentication

Add authentication to your FastAPI app:

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends

security = HTTPBearer()

@app.post("/extract")
async def extract_pdf(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    file: UploadFile = File(...),
    # ... other parameters
):
    # Verify token
    if credentials.credentials != "your-secret-token":
        raise HTTPException(status_code=401, detail="Invalid token")
    # ... rest of the code
```

### Network Security

- Use Azure Private Endpoints for secure communication
- Implement rate limiting
- Add input validation and file size limits

## Step 6: Monitoring and Scaling

### Azure Monitor Integration

```bash
# Enable logging
az monitor diagnostic-settings create \
  --name diagnostics \
  --resource /subscriptions/.../resourceGroups/rag-pdf-rg/providers/Microsoft.ContainerInstance/containerGroups/rag-pdf-extractor \
  --logs '[{"category": "ContainerInstanceLog", "enabled": true}]' \
  --metrics '[{"category": "AllMetrics", "enabled": true}]' \
  --workspace /subscriptions/.../resourceGroups/.../providers/Microsoft.OperationalInsights/workspaces/...
```

### Scaling

For production workloads, consider:
- Azure Kubernetes Service (AKS) for auto-scaling
- Azure Functions for serverless deployment
- Azure API Management for API gateway

## Troubleshooting

### Common Issues

1. **Container fails to start**: Check logs with `az container logs`
2. **API returns 500**: Check application logs in Azure Monitor
3. **File upload fails**: Verify file size limits and content-type
4. **Copilot connector fails**: Test the API directly first

### Local Development

```bash
# Run with docker-compose
docker-compose up --build

# Test API
curl -X POST "http://localhost:8000/extract" \
     -F "file=@test.pdf" \
     -F "format_type=simple"
```