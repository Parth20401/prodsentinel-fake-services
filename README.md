# ProdSentinel Fake Services

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109%2B-009688?style=for-the-badge&logo=fastapi)
![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-Enabled-purple?style=for-the-badge&logo=opentelemetry)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**ProdSentinel Fake Services** is a "Chaos Generator" and telemetry emitter designed to simulate a realistic microservices environment. It generates structured logs, distributed traces, and deterministic failures (latency, errors) to test the observation capabilities of the ProdSentinel platform.

## 🎯 Purpose

*   **Simulate Real-World Traffic**: Mimics a standard E-commerce flow (Checkout -> Payment -> Inventory).
*   **Generate Telemetry**: Produces rich, correlated logs and OpenTelemetry traces.
*   **Inject Faults**: Deterministically injects errors (e.g., 500s, timeouts) to verify incident detection logic.

## 🏗️ Microservices Architecture

The system consists of three interconnected services:

```mermaid
graph LR
    User -->|POST /checkout| GW["API Gateway<br/>(Port 8000)"]
    GW -->|POST /pay| Pay["Payment Service<br/>(Port 8001)"]
    GW -->|GET /inventory| Inv["Inventory Service<br/>(Port 8002)"]
    
    style GW fill:#ff9f43,stroke:#333,stroke-width:2px
    style Pay fill:#ee5253,stroke:#333,stroke-width:2px
    style Inv fill:#54a0ff,stroke:#333,stroke-width:2px
```

### Service Descriptions

| Service | Port | Description | Fault Behavior |
| :--- | :--- | :--- | :--- |
| **API Gateway** | `8000` | Entry point for requests. Handles routing and initial trace context creation. | Pass-through. |
| **Payment Service** | `8001` | Processes payment transactions. | Randomly fails with "Card Declined" or Gateway Timeouts. |
| **Inventory Service** | `8002` | Checks stock availability. | Injects random latency spikes to simulate database contention. |

## 🛠️ Usage Guide

### Prerequisites

*   Python 3.11+
*   Virtual environment recommended.

### Installation & Running

For convenience, each service should be run in a separate terminal.

#### 1. API Gateway
```bash
cd app/api-gateway
pip install -r requirements.txt
# Set PYTHONPATH to include source root
# Windows (PowerShell)
$env:PYTHONPATH="../../"; uvicorn main:app --reload --port 8000
```

#### 2. Payment Service
```bash
cd app/payment-service
pip install -r requirements.txt
# Windows (PowerShell)
$env:PYTHONPATH="../../"; uvicorn main:app --reload --port 8001
```

#### 3. Inventory Service
```bash
cd app/inventory-service
pip install -r requirements.txt
# Windows (PowerShell)
$env:PYTHONPATH="../../"; uvicorn main:app --reload --port 8002
```

> **Note**: A set of `.bat` scripts (e.g., `run_api_gateway.bat`) is also provided in the root directory for Windows users to quickly start services.

## 💥 Chaos Scenarios

Trigger specific scenarios by hitting the checkout endpoint:

### Successful Flow
```bash
curl -X POST http://localhost:8000/checkout/order-success
```
*   **Result**: 200 OK.
*   **Trace**: Complete path through all 3 services.

### Payment Failure
```bash
curl -X POST http://localhost:8000/checkout/order-fail-pay
```
*   **Result**: 500 Internal Server Error (Payment Failed).
*   **Trace**: `Gateway -> Payment (Error)`

### Inventory Latency
```bash
curl -X POST http://localhost:8000/checkout/order-slow-inv
```
*   **Result**: 200 OK (but slow).
*   **Trace**: `Gateway -> Payment -> Inventory (Long Span)`

## 🔭 Observability Implementation

*   **Middleware**: Custom middleware injects `trace_id` into every log entry.
*   **Logging**: All logs are JSON-formatted for machine parsing.
*   **Tracing**: OpenTelemetry SDK integrated for span propagation.

