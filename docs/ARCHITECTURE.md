# SupplyShield AI — System Architecture

> Editable Mermaid source diagrams for the platform. All mockups live in `docs/assets/` and display synthetic demo data.

## 1. End-to-End System Architecture

```mermaid
flowchart TB
    subgraph Sources["Users, Edge IoT & External Open APIs"]
        U["Stakeholders (Farmer · Transporter · Warehouse · Buyer · Ops Admin)"]
        IOT["IoT Sensors / Python Simulator (MQTT)"]
        EXT["External Adapters (Open-Meteo · Agmarknet · OSRM · Nominatim)"]
    end

    subgraph Edge["API & Realtime Gateway"]
        WEB["Next.js Web App (TypeScript · MapLibre · OpenFreeMap)"]
        API["FastAPI Gateway (REST · WebSockets · OAuth2 JWT · RBAC)"]
        MQTT["Eclipse Mosquitto (MQTT Broker)"]
    end

    subgraph Async["Event & Job Processing"]
        VALKEY["Valkey (Cache · Broker · Pub/Sub)"]
        CELERY["Celery Workers (Scoring · Alerts · Ingestion)"]
    end

    subgraph Agents["LangGraph Multi-Agent Orchestrator"]
        SUP["Master Supervisor Agent (Routing · State · Retries)"]
        CORE["6 Core MVP Agents (Monitor · Spoilage · Warehouse · Buyer · Route · Planner)"]
        HITL["Human Approval Gate (LangGraph interrupt checkpoint)"]
        EXEC["Execution & Verification (MCP Tools · Audit Recorder)"]
    end

    subgraph Intel["Deterministic Intelligence & Knowledge Engines"]
        ML["Spoilage & Risk Engine (scikit-learn · XGBoost)"]
        OPT["Logistics Engine (PostGIS · OSRM/Valhalla · OR-Tools)"]
        RAG["Food Knowledge RAG (Qdrant / pgvector · BGE Embeddings)"]
        LLM["LLM Adapter (Ollama Local · Mock Default · Optional Gemini/Groq)"]
    end

    subgraph Data["Persistent Storage & Observability"]
        PG["PostgreSQL 16 + PostGIS + Checkpoints + Audit Logs"]
        OBJ["Object Storage (Local FS / SeaweedFS)"]
        OBS["Mailpit (Dev SMTP) · Telegram Bot · Langfuse (Optional MIT)"]
    end

    U --> WEB
    WEB <-->|"REST + WebSocket"| API
    IOT -->|"MQTT telemetry"| MQTT
    MQTT --> CELERY
    EXT -->|"Cached HTTP adapters"| CELERY

    API <--> VALKEY
    API --> PG
    API --> OBJ
    VALKEY <--> CELERY
    CELERY --> PG
    CELERY -->|"Trigger risk event"| SUP

    SUP <--> CORE
    CORE --> ML
    CORE --> OPT
    CORE --> RAG
    CORE <--> LLM
    SUP --> HITL
    HITL <-->|"Approve / Modify / Reject"| API
    HITL -->|"Approved"| EXEC
    EXEC --> OBS
    EXEC --> PG
    SUP --> PG
    CORE -.->|"Optional traces"| OBS
```

## 2. LangGraph Multi-Agent Workflow

```mermaid
flowchart TD
    A(["Shipment / IoT Event"]) --> B["Master Supervisor"]
    B --> C["Shipment & IoT Monitoring Agent"]
    C --> D["Enrich Context (Weather + Traffic Adapters)"]
    D --> E["Spoilage Risk ML Agent"]
    E --> F{"Risk Score >= Threshold?"}
    F -->|No| G["Log Normal State & Continue Monitoring"]
    G --> B
    F -->|Yes| H["Open Rescue Case (Status: INVESTIGATING)"]

    subgraph Subgraph["Parallel Rescue Planning Subgraph"]
        H --> I["Warehouse Discovery Agent (PostGIS)"]
        H --> J["Buyer Discovery Agent (SQL + Match)"]
        H --> K["Route Optimization Agent (OSRM + OR-Tools)"]
    end

    I --> L["Rescue Planner & Cost-Risk Ranker"]
    J --> L
    K --> L
    L --> M["Policy & Grounding Guardrail Check"]
    M --> N["Human Approval Gate (LangGraph interrupt)"]

    N -->|Approved| O["Execute Approved Plan (MCP + Notifications)"]
    N -->|Modified| L
    N -->|Rejected / Escalate| P["Mark Escalated & Alert Ops Admin"]

    O --> Q["Delivery & Quality Verification Agent"]
    Q --> R{"Verification Passed?"}
    R -->|Yes| S["Close Rescue Case + Persist Audit Log"]
    R -->|No| P
```

## 3. Core Rescue Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor SIM as IoT Sensor / Simulator
    participant MQTT as Mosquitto + Celery
    participant DB as PostgreSQL + PostGIS
    participant SUP as LangGraph Supervisor
    participant ML as Spoilage ML Tool
    participant GEO as Warehouse / Buyer / Route Tools
    participant LLM as LLM Adapter (Mock / Ollama)
    actor ADM as Ops Admin (Web UI)
    participant NOTIF as Mailpit / Telegram

    SIM->>MQTT: Telemetry (SHP-1042, 18.5C, 82% RH, GPS)
    MQTT->>DB: Persist sensor_reading (data_source=synthetic_demo)
    MQTT->>SUP: Trigger threshold event (temp > 13C)
    SUP->>ML: Score(product=tomato, temp_hist, delay=9.5h)
    ML-->>SUP: risk=78/100, drivers=[temp_excursion, eta_delay]
    par Parallel Grounded Discovery
        SUP->>GEO: PostGIS query temp-compatible warehouses (50 km)
        GEO-->>SUP: Grounded warehouse list + verified_at + est cost
        SUP->>GEO: Query active buyers matching tomatoes (30 km)
        GEO-->>SUP: Split buyer matches + commitment_status
        SUP->>GEO: OSRM + OR-Tools compare original vs bypass routes
        GEO-->>SUP: Alt route polylines + distance + ETA delta
    end
    SUP->>LLM: Draft narrative strictly from tool JSON
    LLM-->>SUP: Grounded summary + caveats
    SUP->>DB: Save rescue_recommendations + pause via interrupt()
    DB-->>ADM: WebSocket alert (Approval Required)
    ADM->>DB: POST /approvals (approve / modify / reject)
    DB-->>SUP: Resume checkpoint from Postgres
    SUP->>NOTIF: Dispatch approved alert
    SUP->>DB: Write audit_logs + agent_tool_calls
    ADM->>DB: Submit post-delivery verification checklist
    SUP->>DB: Close case only if verification_passed = true
```

## 4. Database Entity-Relationship Diagram

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ USERS : employs
    ORGANIZATIONS ||--o{ SHIPMENTS : owns
    ORGANIZATIONS ||--o{ WAREHOUSES : operates
    ORGANIZATIONS ||--o{ BUYERS : manages
    PRODUCTS ||--o{ SHIPMENT_ITEMS : classifies

    USERS ||--o{ APPROVALS : decides
    VEHICLES ||--o{ SHIPMENTS : carries
    SHIPMENTS ||--|{ SHIPMENT_ITEMS : contains
    SHIPMENTS ||--o{ GPS_EVENTS : logs
    SHIPMENTS ||--o{ SENSOR_READINGS : records
    SHIPMENTS ||--o{ SPOILAGE_PREDICTIONS : evaluates
    SHIPMENTS ||--o{ RESCUE_CASES : triggers

    RESCUE_CASES ||--o{ RESCUE_RECOMMENDATIONS : proposes
    RESCUE_CASES ||--o{ APPROVALS : gates
    RESCUE_CASES ||--o{ NOTIFICATIONS : dispatches
    RESCUE_CASES ||--o{ INSPECTIONS : verifies
    RESCUE_CASES ||--o{ AGENT_RUNS : traces
    AGENT_RUNS ||--o{ AGENT_TOOL_CALLS : invokes

    WAREHOUSES ||--o{ WAREHOUSE_CAPACITY : tracks
    WAREHOUSES ||--o{ INVENTORY : stores
    BUYERS ||--o{ PURCHASE_ORDERS : places

    ORGANIZATIONS ||--o{ AUDIT_LOGS : audits
```

## 5. Local-First Docker Compose Topology

```mermaid
flowchart TB
    subgraph Laptop["Developer Laptop — docker compose up"]
        direction LR
        subgraph Core["Default Core Profile (~2–3 GB RAM)"]
            FE["frontend (Next.js :3000)"]
            BE["backend (FastAPI :8000)"]
            DB["postgres (PG16 + PostGIS :5432)"]
            VK["valkey (:6379)"]
            CW["celery-worker"]
            MQ["mosquitto (MQTT :1883)"]
            MP["mailpit (SMTP UI :8025)"]
        end
        subgraph OptAI["Optional: --profile ai"]
            OL["ollama (:11434)"]
            QD["qdrant (:6333)"]
        end
        subgraph OptGeo["Optional: --profile geo"]
            OS["osrm-backend (:5000)"]
        end
        subgraph OptObs["Optional: --profile obs"]
            LF["langfuse (:3001)"]
        end
    end

    FE <--> BE
    BE <--> DB
    BE <--> VK
    CW <--> VK
    CW --> DB
    MQ --> CW
    CW --> MP
    BE -.-> OL
    BE -.-> QD
    BE -.-> OS
    BE -.-> LF
```
