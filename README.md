# 🌐 Self-Healing RAG Pipeline: Enterprise Knowledge OS

[![Production Ready](https://img.shields.io/badge/Status-Production--Ready-brightgreen?style=for-the-badge&logo=github)](https://github.com/Ananthapadmanabhan333/Self-Healing-Rag-Pipline-)
[![Architecture](https://img.shields.io/badge/Architecture-Multi--Agent%20LangGraph-blue?style=for-the-badge&logo=diagrams.net)](https://langchain-ai.github.io/langgraph/)
[![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.10-red?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Frontend](https://img.shields.io/badge/Frontend-Next.js%2015%20%7C%20TypeScript-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![Database](https://img.shields.io/badge/Vector%20DB-Qdrant%20%7C%20Redis-orange?style=for-the-badge&logo=qdrant)](https://qdrant.tech/)
[![Orchestrator](https://img.shields.io/badge/DevOps-Docker%20%7C%20Kubernetes-cyan?style=for-the-badge&logo=kubernetes)](https://kubernetes.io/)

A production-grade, enterprise-scale **Self-Healing RAG (Retrieval-Augmented Generation) Pipeline** designed as a unified knowledge operating system. By combining high-fidelity hybrid search, stateful multi-agent LangGraph orchestrations, real-time Critic verification guardrails, and cloud-native observability, this platform eliminates hallucinations and ensures reliable context delivery under all query conditions.

The platform replicates key functions of:
*   **Perplexity AI** (Deep hybrid semantic query expansion and cited, hallucination-free generation).
*   **LangGraph** (Stateful, thread-safe, multi-agent orchestration state graphs).
*   **OpenAI Evals** (Continuous automatic evaluation of confidence, groundedness, and hallucination scores).
*   **Datadog / LangSmith** (Real-time microsecond-resolution step latency tracing and Prometheus metrics).

---

## 🏗️ System Architecture & Cognitive Workflow

The core architecture operates as an autonomous feedback loop. When a query is submitted, it is processed through a sequence of specialized agents. If the **Critic Agent** detects that the generated answer is suboptimal (e.g., high hallucination risk or low groundedness), it engages the **Reflection Agent** to perform a root-cause analysis. This feedback is fed back into the **Query Rewriter Agent**, initiating a self-healing iteration to refine the context retrieval and generation.

```mermaid
graph TD
    UserQuery([User Input Query]) --> SecShield[Security & Shield Engine]
    SecShield --> |Sanitized Query| GraphStart[Graph Engine Entry]
    
    subgraph Multi-Agent Graph Loop
        GraphStart --> Rewriter[1. Query Rewriter Agent]
        Rewriter --> |Optimized Subqueries| Retrieval[2. Retrieval Agent]
        Retrieval --> |Lexical + Qdrant Dense| Reranker[3. Reranker Agent]
        Reranker --> |Semantic Context Selection| Generator[4. Generator Agent]
        Generator --> |Draft Cited Answer| Critic[5. Critic Evaluator Agent]
        
        Critic --> |Is Healthy? YES| FinalResponse[7. Final Response Agent]
        Critic --> |Is Healthy? NO & Retries < Max| Reflection[6. Reflection Agent]
        Critic --> |Is Healthy? NO & Retries >= Max| FinalResponse
        
        Reflection --> |Root Cause Feedback Triggers| Rewriter
    end
    
    FinalResponse --> |Approval / Secure Refusal| ClientOutput[WebSocket Token Stream / REST Response]
    
    %% Observability Streams
    Critic -.-> Telemetry[Prometheus Metric Scrapers]
    FinalResponse -.-> Telemetry
    Telemetry -.-> DBLog[(PostgreSQL Telemetry DB)]
```

### The Multi-Agent Orchestral Nodes:
1.  **Query Rewriter Agent ([query_rewriter.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/query_rewriter.py))**: Semantically expands the query and breaks it down into search-friendly subqueries, incorporating previous feedback during self-healing loops.
2.  **Retrieval Agent ([retrieval.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/retrieval.py))**: Performs hybrid keyword (BM25 lexical) and vector (Qdrant dense) search to extract the most relevant snippets.
3.  **Reranker Agent ([reranker.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/reranker.py))**: Uses a cross-encoder model to re-evaluate and compress the retrieved context documents, passing only high-scoring segments.
4.  **Generator Agent ([generator.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/generator.py))**: Generates an exhaustive answer backed by inline mathematical source citations (e.g., `[Doc 1]`, `[Doc 2]`).
5.  **Critic Evaluator Agent ([critic.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/critic.py))**: Scores the generation on four axes: Hallucination Rate, Groundedness, Source Alignment, and Synthesized Confidence.
6.  **Reflection Agent ([reflection.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/reflection.py))**: Diagnoses failures on suboptimal scores, generating instructions on how to adjust parameters for the next iteration.
7.  **Final Response Agent ([final_response.py](file:///c:/Users/Ananthapadmanabhan/Desktop/Self%20Healing%20Rag%20Pipeline/backend/app/agents/final_response.py))**: Formulates the final secure payload, handling user citations or outputting a secure graceful refusal.

---

## 📂 Repository Directory Structure

```text
├── .github/
│   └── workflows/
│       └── ci-cd.yml             # CI/CD: Automated PyTest, Docker packaging, & k8s dry-runs
├── backend/
│   ├── app/
│   │   ├── agents/               # Stateful multi-agent graph orchestrations
│   │   │   ├── states.py         # Thread-safe graph states
│   │   │   ├── query_rewriter.py # Semantic expansion node
│   │   │   ├── retrieval.py      # Qdrant + Lexical search node
│   │   │   ├── reranker.py       # Cross-encoder rank compressor
│   │   │   ├── generator.py      # Cited text generator
│   │   │   ├── critic.py         # Grounding & hallucination evaluator
│   │   │   ├── reflection.py     # Root-cause diagnostic node
│   │   │   ├── final_response.py # Response validation & refusals
│   │   │   └── graph.py          # LangGraph compilation & router
│   │   ├── core/
│   │   │   ├── config.py         # Pydantic Settings env loader
│   │   │   ├── logging.py        # Cloud-native structured JSON logger
│   │   │   └── security.py       # PII redactors, prompt injection shields
│   │   ├── db/
│   │   │   ├── models.py         # SQLAlchemy postgres relational schemas
│   │   │   ├── session.py        # Database connection pool setups
│   │   │   ├── qdrant.py         # Qdrant collection vectors client
│   │   │   └── redis.py          # Cache & sliding window rate limiter
│   │   ├── models/
│   │   │   └── schemas.py        # Pydantic API response & query contracts
│   │   ├── services/
│   │   │   ├── chunking.py       # Recursive & semantic character chunkers
│   │   │   ├── document_parser.py# PDF, DOCX, MD parsers
│   │   │   ├── embeddings.py     # OpenAI Text-embedding client
│   │   │   ├── memory.py         # Thread session persistence
│   │   │   ├── rerank.py         # Reciprocal Rank Fusion algorithms
│   │   │   └── telemetry.py      # Prometheus scaper & OTEL metrics registry
│   │   ├── api/                  # FastAPI routers
│   │   │   ├── auth.py           # Authentication & session controls
│   │   │   ├── query.py          # WebSocket streams & REST endpoints
│   │   │   ├── ingestion.py      # Document parse & pipeline ingestion
│   │   │   ├── metrics.py        # Prometheus scraper endpoint
│   │   │   ├── agents.py         # Dynamic threshold config editor
│   │   │   └── base.py           # Base API router registry
│   │   ├── main.py               # FastAPI application bootstrapper
│   │   └── run.py                # Local development runner
│   ├── tests/
│   │   └── test_agents.py        # Comprehensive graph test suites
│   ├── requirements.txt          # Python requirements
│   └── Dockerfile                # Multi-stage optimized production Dockerfile
├── frontend/
│   ├── app/
│   │   ├── dashboard/            # Core dashboard view controller
│   │   │   ├── uploads/          # File upload interfaces
│   │   │   ├── metrics/          # Monitoring dashboards
│   │   │   ├── admin/            # Dynamic overrides configuration
│   │   │   └── page.tsx          # Chat console & real-time trace visualizer
│   │   ├── login/
│   │   │   └── page.tsx          # Glassmorphic signing panel
│   │   ├── globals.css           # Premium HSL dark design tokens
│   │   ├── layout.tsx            # Global SEO layout wraps
│   │   └── page.tsx              # Introductory workspace landing page
│   ├── components/
│   │   ├── sidebar-nav.tsx       # Navigation layout controllers
│   │   ├── trace-visualizer.tsx  # Microsecond agent trace visualizer tree
│   │   └── agent-graph-flow.tsx  # Dynamic interactive agent SVG state machine
│   ├── package.json              # Next.js 15 manifests
│   ├── tsconfig.json             # TS specifications
│   ├── tailwind.config.ts        # Custom HSL layout colors
│   └── Dockerfile                # Next.js optimized runner Dockerfile
├── k8s/
│   └── production-deploy.yaml    # Kubernetes manifests (Deployments, HPA, Services, PVC)
├── docker-compose.yml            # Local microservices orchestrator
└── prometheus.yml                # Prometheus scraping metrics targets
```

---

## ⚡ Quickstart Deployment

### 🐳 Option A: Complete Local Cloud Orchestration (Docker Compose)

Launch the complete enterprise cluster (PostgreSQL, Redis, Qdrant, Prometheus, FastAPI backend, Next.js frontend) with a single command:

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/Ananthapadmanabhan333/Self-Healing-Rag-Pipline-.git
    cd Self-Healing-Rag-Pipline-
    ```

2.  **Fire up the Docker Containers**:
    ```bash
    docker-compose up --build -d
    ```

3.  **Explore the Microservice Ports**:
    *   **Frontend Dashboard Console**: `http://localhost:3000`
    *   **FastAPI REST Swagger Docs**: `http://localhost:8000/docs`
    *   **Prometheus Metric Scraper**: `http://localhost:9090`
    *   **Qdrant Vector DB Dashboard**: `http://localhost:6333/dashboard`
    *   **Redis Cache Server**: `redis://localhost:6379`
    *   **Postgres Relational Store**: `postgresql://postgres:postgres@localhost:5432/self_healing_rag`

---

### 💻 Option B: Local Developer Environments

#### 1. Backend Service Setups
Navigate to `backend`, establish your environments, and launch Python:
```bash
cd backend
# Create and activate your virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install system requirements
pip install -r requirements.txt

# Launch development API server
python run.py
```

#### 2. Frontend Next.js Setups
Navigate to `frontend`, pull dependencies, and run next:
```bash
cd ../frontend
# Pull node dependencies
npm install

# Launch next.js dev hot-reload server
npm run dev
```
Open `http://localhost:3000` to enter the Command Workspace!

---

## 🛡️ Seeded Administrative Credentials

The database comes pre-seeded with administrative credentials, allowing immediate exploration of the chat dashboard, admin settings, and document upload interfaces:

*   **Username**: `admin`
*   **Password**: `EnterpriseAdminSecure2026!`
*   **Role**: Superuser (Grants full capabilities across charts, quality override sliders, and vector uploads).

---

## 🔬 Autonomous Self-Healing Simulation Walkthrough

A key highlight of this repository is the built-in **Self-Healing Simulation Engine**, which allows testing the multi-agent retry logic deterministically without requiring live LLM keys or external cloud dependencies.

1.  **Access the Dashboard**: Open `http://localhost:3000` and sign in using the administrative credentials.
2.  **Activate Simulation Mode**: In the Chat interface, toggle the **Simulate Self-Healing Loop** switch next to the search input.
3.  **Execute a Failure Query**: Submit any query containing the keyword `simulate-failure` (e.g., *“simulate-failure: Retrieve database shard info”*).
4.  **Observe the Execution Flow**:
    *   **First Pass (Failure)**: The **Critic Evaluator** runs, detects simulated low groundedness (e.g., Confidence 55%, Hallucination 45%), and triggers an evaluation breach.
    *   **Self-Healing Engagement**: Instead of returning an incorrect answer to the user, the **Reflection Agent** conducts a diagnostic analysis and triggers a rollback.
    *   **Second Pass (Healed)**: The **Query Rewriter** reformulates the prompt, the **Retrieval** and **Reranker** agents fetch optimized mock documents, and the **Generator** outputs a corrected response.
    *   **Critic Approval**: The Critic re-runs, verifies perfect alignment (Confidence 95%, Hallucination 5%), and streams the finalized answer directly to your chat interface.
5.  **Telemetry Audit**: Inspect the **Trace Tree Visualizer** in the right-side drawer to review execution times, token usages, and structural updates for every single agent node in the loop.

---

## 🪐 Enterprise Kubernetes Orchestration

For high-availability production environments, the `k8s/` directory contains standard Kubernetes manifests:

*   **Namespaced Isolation**: The entire stack is deployed under the isolated `self-healing-rag` namespace.
*   **Stateful Services**: Qdrant is deployed using a `StatefulSet` attached to a 20Gi `PersistentVolumeClaim` (PVC) for durable storage.
*   **Horizontal Scaling**: The FastAPI backend is configured with a `HorizontalPodAutoscaler` (HPA) that dynamically scales between 2 and 10 pods based on CPU consumption.
*   **Load Balancing**: The Next.js client is mapped to a standard `LoadBalancer` Service to gracefully route external ingress traffic.

To deploy the cluster:
```bash
kubectl apply -f k8s/production-deploy.yaml
```

---

## 🛠️ Automated CI/CD Workflows

The codebase features an automated GitHub Actions suite configured in `.github/workflows/ci-cd.yml` that triggers on every push or pull request to the `main` branch:

1.  **Test Job**: Boots up Python 3.10, installs required backend dependencies, and executes comprehensive unit testing suites via PyTest.
2.  **Package Job**: Executes concurrent Docker builds for both `backend` and `frontend` images using multi-stage builds.
3.  **Validate Job**: Automates Kubernetes manifest validation dry-runs using `kubectl` to ensure syntax validation prior to deployments.

---

## 📬 Connect with the Architect

*   **Author**: Ananthapadmanabhan
*   **GitHub**: [@Ananthapadmanabhan333](https://github.com/Ananthapadmanabhan333)
*   **Repository Link**: [Self-Healing-Rag-Pipline-](https://github.com/Ananthapadmanabhan333/Self-Healing-Rag-Pipline-)
