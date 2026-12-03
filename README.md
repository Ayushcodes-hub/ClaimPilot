# ClaimPilot
### Agentic AI for Intelligent Motor Insurance Investigation

**Plan. Investigate. Correlate. Explain.**

ClaimPilot is an Agentic AI-powered motor insurance claims investigation and intelligence platform. It coordinates specialized AI agents to examine insurance claims, analyze structured information, identify investigation indicators, process supporting documents, correlate evidence, and generate structured investigation reports.

Instead of relying on a single AI model to perform every task, ClaimPilot uses a coordinated, tool-oriented architecture in which specialized agents perform distinct operations under a bounded planning and execution process.

The platform combines **Agentic AI, Generative AI, Deep Learning, Natural Language Processing, document intelligence, semantic analysis, and explainable risk assessment** to support evidence-driven insurance investigation.

<p align="center">
  <a href="https://claimpilot-xi.vercel.app/">
    <img src="https://img.shields.io/badge/LAUNCH%20APPLICATION-2563EB?style=for-the-badge&logo=vercel&logoColor=white" alt="Launch ClaimPilot"/>
  </a>
  <a href="https://github.com/Ayushcodes-hub/ClaimPilot">
    <img src="https://img.shields.io/badge/EXPLORE%20SOURCE%20CODE-181717?style=for-the-badge&logo=github&logoColor=white" alt="Source Code"/>
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Architecture-Agentic%20AI-7C3AED?style=flat-square"/>
  <img src="https://img.shields.io/badge/Domain-InsurTech-0D9488?style=flat-square"/>
  <img src="https://img.shields.io/badge/Intelligence-Deep%20Learning-0891B2?style=flat-square"/>
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square&logo=react&logoColor=black"/>
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white"/>
  <img src="https://img.shields.io/badge/LLM-Groq-F55036?style=flat-square"/>
  <img src="https://img.shields.io/badge/Hosting-Vercel-000000?style=flat-square&logo=vercel&logoColor=white"/>
</p>

---

## Contents

- [01. The Vision](#-01-the-vision)
- [02. The Problem](#-02-the-problem)
- [03. The Agentic AI Approach](#-03-the-agentic-ai-approach)
- [04. Investigation Workflow](#-04-investigation-workflow)
- [05. Multi-Agent System](#-05-multi-agent-system)
- [06. Dynamic Agent Orchestration](#-06-dynamic-agent-orchestration)
- [07. Intelligence Engines](#-07-intelligence-engines)
- [08. Deep Learning Architecture](#-08-deep-learning-architecture)
- [09. Document and Evidence Intelligence](#-09-document-and-evidence-intelligence)
- [10. ClaimPilot Copilot](#-10-claimpilot-copilot)
- [11. Application and Data Architecture](#-11-application-and-data-architecture)
- [12. Technology Stack](#-12-technology-stack)
- [13. API Architecture](#-13-api-architecture)
- [14. Security and Responsible AI](#-14-security-and-responsible-ai)
- [15. Repository Structure](#-15-repository-structure)
- [16. Getting Started](#-16-getting-started)
- [17. Configuration](#-17-configuration)
- [18. Engineering and Reliability](#-18-engineering-and-reliability)
- [19. Future Development](#-19-future-development)
- [20. Frequently Asked Questions](#-20-frequently-asked-questions)
- [21. Documentation and Resources](#-21-documentation-and-resources)

---

## 01. The Vision

Insurance investigation is fundamentally an information and evidence problem.

An investigator may need to understand a claimant's description, examine policy information, review vehicle details, inspect documents, compare records, identify inconsistencies, and determine which additional checks are necessary.

These activities are interconnected, but they require different analytical capabilities.

**ClaimPilot approaches this challenge through Agentic AI.**

Its architecture coordinates specialized agents that can:

- Understand the available claim context.
- Determine which investigation operations are relevant.
- Select appropriate specialist agents.
- Execute approved analytical tools.
- Observe and interpret their outputs.
- Continue the investigation when further checks are necessary.
- Consolidate findings into a structured investigation report.

The objective is not to replace professional investigators. It is to organize fragmented information into a more structured, explainable, and actionable investigation workflow.

### Project identity

| Attribute | Description |
|---|---|
| Project | ClaimPilot |
| Category | InsurTech |
| Primary concept | Agentic AI |
| Application domain | Motor insurance |
| Core architecture | Bounded multi-agent orchestration |
| Language intelligence | Generative AI and NLP |
| Neural analysis | FT-Transformer |
| Semantic intelligence | Sentence Transformers |
| Document intelligence | OCR and information extraction |
| Risk intelligence | Explainable rule-based assessment |
| Backend | Python and FastAPI |
| Frontend | React and Vite |
| Database | PostgreSQL through Supabase |
| LLM inference | Groq |

---

## 02. The Problem

Motor insurance investigations involve information distributed across different sources.

| Investigation challenge | Why it matters |
|---|---|
| Fragmented claim information | Relevant details may be distributed across several records. |
| Unstructured descriptions | Similar incidents can be described using different language. |
| Complex supporting documents | Important information may exist inside PDFs, Word files, and images. |
| Inconsistent information | Values in documents may differ from values recorded in claims. |
| Multiple investigation checks | Different checks require different analytical approaches. |
| Limited investigation context | Individual findings need to be interpreted together. |
| Reporting complexity | Investigators need a concise and organized view of the available evidence. |

A conventional chatbot generally focuses on responding to a user's message.

An Agentic AI system goes further: it can coordinate a sequence of bounded operations to investigate a defined objective.

That distinction is the foundation of ClaimPilot.

---

## 03. The Agentic AI Approach

ClaimPilot is designed around a coordinated system of specialized agents rather than one unrestricted general-purpose AI operation.

Each agent has a defined responsibility, and the orchestration layer determines which agents should participate in a particular investigation.

### The core design

1. **Understand:** Establish the claim context and identify available information.
2. **Plan:** Select the next appropriate investigation operation.
3. **Execute:** Invoke an eligible specialist agent through an approved tool.
4. **Observe:** Collect the result and update the investigation state.
5. **Replan:** Determine whether another operation is necessary.
6. **Synthesize:** Consolidate relevant findings into a structured report.
7. **Review:** Keep the final investigation subject to human verification.

### Architecture at a glance

```mermaid
flowchart TD
    A["Claim and Supporting Information"] --> B["Intake Agent"]
    B --> C["Agentic Planning Engine"]

    C --> D{"Select Eligible Operation"}

    D --> E["Risk Agent"]
    D --> F["Deep Learning Agent"]
    D --> G["Similarity Agent"]
    D --> H["Document Agent"]
    D --> I["Evidence Agent"]

    E --> J["Observation and Results"]
    F --> J
    G --> J
    H --> J
    I --> J

    J --> K{"Further Investigation Needed?"}
    K -->|Yes| C
    K -->|No| L["Groq Investigation Agent"]

    L --> M["Structured Investigation Report"]
    M --> N["Human Investigator Review"]
```

The planner operates within defined execution boundaries. It does not receive unrestricted permission to execute arbitrary tools.

### Why specialized agents?

A rule-based engine, a neural model, a semantic embedding model, and a document extraction pipeline solve different problems.

Combining them through an orchestration layer makes it possible to use the appropriate capability for each investigation task.

---

## 04. Investigation Workflow

A typical ClaimPilot investigation follows this conceptual workflow.

### Stage 1 — Claim intake

The system establishes the investigation context using available information, including:

- Claim identifier.
- Insurance category.
- Claim amount.
- Incident description.
- Motor-related details.
- Associated document availability.
- Eligible historical claim candidates.

### Stage 2 — Investigation planning

The Planning Agent evaluates the context and selects an appropriate specialist operation.

The selection depends on available data and the operations that have already been completed.

### Stage 3 — Specialist analysis

Eligible agents perform their respective tasks:

- Risk assessment.
- Structured motor claim inference.
- Semantic claim comparison.
- Document processing.
- Evidence correlation.

### Stage 4 — Observation and coordination

The orchestration layer collects agent results, records execution status, and determines whether further investigation is appropriate.

### Stage 5 — Investigation synthesis

The Groq-powered investigation component receives a summarized representation of the available findings and generates a structured report.

### Stage 6 — Human verification

The report identifies findings, missing information, and recommended actions. An authorized investigator remains responsible for evaluating the underlying evidence and making consequential decisions.

---

## 05. Multi-Agent System

ClaimPilot defines eight specialized agent roles within its investigation architecture.

| Agent | Responsibility |
|---|---|
| Intake Agent | Establishes claim context and information availability. |
| Planning Agent | Coordinates investigation operations and selects eligible tools. |
| Risk Agent | Evaluates configured risk conditions and investigation indicators. |
| DL Agent | Runs the FT-Transformer-based structured motor claim model. |
| Similarity Agent | Identifies semantically similar claim descriptions. |
| Document Agent | Extracts and analyzes information from supporting documents. |
| Evidence Agent | Correlates extracted document fields with claim records. |
| Groq Investigation Agent | Synthesizes investigation findings into a structured report. |

### 5.1 Intake Agent

The Intake Agent prepares the information required for subsequent investigation.

It establishes what information is available and which operations can reasonably be executed.

Its context includes claim attributes, motor detail availability, associated documents, and eligible comparison candidates.

This initial stage prevents the orchestration system from treating every investigation as identical.

### 5.2 Planning Agent

The Planning Agent is the central coordinator.

It evaluates:

- The current investigation state.
- Available specialist tools.
- Completed operations.
- Previous agent observations.
- Eligibility conditions.
- Investigation results.

When configured, Groq-hosted LLM inference helps determine which eligible operation should execute next.

The planner returns a structured decision that must correspond to an approved operation or an investigation-completion decision.

### 5.3 Risk Agent

The Risk Agent evaluates configured conditions using the rule-based risk engine.

Examples include:

- Missing required information.
- Invalid or unusual claim amounts.
- Invalid or future incident dates.
- Very short incident descriptions.
- Potential duplicate patterns based on policy number, incident date, and claim amount.

Its output includes a numerical score, risk level, individual reasons, investigation flags, missing information, and a review recommendation.

The resulting score is an investigation-priority indicator, not a probability of fraud.

### 5.4 DL Agent

The DL Agent connects the investigation architecture to the structured Deep Learning model.

It invokes the FT-Transformer inference component when sufficient motor-related information is available.

Its responsibilities include:

- Validating model requirements.
- Preparing numerical and categorical features.
- Loading the saved model checkpoint.
- Executing PyTorch inference.
- Interpreting the model output against the configured threshold.
- Returning a structured analytical result.

The model is scoped to motor insurance claims.

### 5.5 Similarity Agent

The Similarity Agent compares claim descriptions using semantic representations.

It uses `sentence-transformers/all-MiniLM-L6-v2` to produce dense text embeddings.

It then uses cosine similarity to identify and rank relevant candidate claims.

The implementation restricts comparison to eligible same-category claims associated with the authenticated user.

Similarity is a discovery mechanism. Similar descriptions do not establish duplicate claims or wrongdoing.

### 5.6 Document Agent

The Document Agent processes supporting insurance documents.

Its responsibilities include:

- Document validation.
- Text extraction.
- OCR for image-based information.
- Insurance information extraction.
- Document classification.
- Preparation of extracted information for subsequent verification.

### 5.7 Evidence Agent

The Evidence Agent compares eligible extracted document information with existing claim records.

Current comparison fields include:

- Policy number.
- Claim number.

It identifies whether the available values match, mismatch, or cannot be compared.

This allows investigators to identify information that needs verification against original records.

### 5.8 Groq Investigation Agent

The Groq Investigation Agent synthesizes the investigation context.

It receives structured information from the specialist operations and produces a report containing:

| Output | Purpose |
|---|---|
| `summary` | Overall investigation summary. |
| `key_findings` | Important observations. |
| `missing_information` | Information requiring clarification. |
| `recommended_actions` | Suggested verification and investigation steps. |
| `human_review_required` | Human oversight requirement. |

The report is validated against the expected structure, and human review remains mandatory.

---

## 06. Dynamic Agent Orchestration

The orchestration layer is one of the most important engineering elements of ClaimPilot.

Rather than executing every agent in a fixed, unconditional sequence, the system uses investigation context and operation eligibility to determine what should happen next.

### Planning and execution cycle

```mermaid
sequenceDiagram
    participant U as Claim Context
    participant P as Planning Agent
    participant L as Groq Planner
    participant T as Specialist Tool
    participant O as Observation State
    participant R as Report Agent

    U->>P: Initialize investigation
    P->>L: Provide bounded investigation context
    L-->>P: Return structured tool decision
    P->>T: Execute approved operation
    T-->>O: Return specialist result
    O-->>P: Update investigation state
    P->>L: Request next decision

    alt Additional investigation required
        L-->>P: Select another eligible operation
        P->>T: Execute next operation
        T-->>O: Return result
        O-->>P: Update state
    else Investigation complete
        L-->>P: Finish investigation
        P->>R: Consolidate findings
        R-->>U: Structured investigation report
    end
```

### Bounded execution controls

| Control | Purpose |
|---|---|
| Maximum eight steps | Limits the investigation loop. |
| Tool allowlist | Restricts which operations can execute. |
| Completed-agent tracking | Prevents repeated execution of completed operations. |
| Eligibility checks | Skips operations without required inputs. |
| Mandatory initial risk assessment | Ensures the configured initial risk operation runs. |
| Planner validation | Rejects invalid operation selections. |
| Deterministic fallback | Provides an alternative planning path. |
| Finish guard | Prevents premature completion when eligible checks remain. |
| Error isolation | Records individual operation failures without automatically terminating all other operations. |

### Context-aware execution

The system considers the availability of the information required by each operation.

For example:

- Without sufficient motor details, the DL Agent is not eligible to run.
- Without relevant candidate claims, semantic comparison is skipped.
- Without associated documents, document and evidence operations are skipped.
- If Groq planning is unavailable or returns an invalid decision, deterministic fallback selection can be used.

### Why this matters

This design introduces a controlled form of autonomy.

The LLM contributes planning intelligence, while application-level rules determine which operations are actually available and enforce execution limits.

The result is a more structured approach than an unrestricted chain of generated instructions.

---

## 07. Intelligence Engines

ClaimPilot integrates several complementary analytical systems.

| Engine | Technology | Primary input | Result |
|---|---|---|---|
| Risk intelligence | Python rule engine | Structured claim attributes | Explainable risk indicators |
| Structured neural intelligence | PyTorch and FT-Transformer | Numerical and categorical motor details | Model score and analytical signal |
| Semantic intelligence | Sentence Transformers | Claim descriptions | Similarity rankings |
| Document intelligence | PyMuPDF, python-docx, Pillow, pytesseract | PDFs, DOCX files, and images | Extracted text and fields |
| Evidence intelligence | Field comparison logic | Claim records and extracted information | Match or mismatch findings |
| Generative intelligence | Groq LLM inference | Investigation context | Structured report and explanations |

These systems are designed to complement one another.

A rule-based score, a neural model score, and a semantic similarity score have different meanings and must not be interpreted interchangeably.

---

## 08. Deep Learning Architecture

Deep Learning is a specialized analytical component within ClaimPilot's wider Agentic AI architecture.

The platform incorporates an **FT-Transformer** implementation for structured motor insurance claim analysis.

### 8.1 FT-Transformer

FT-Transformer is a Transformer-based neural architecture designed for tabular data.

Traditional language Transformers operate on token representations. FT-Transformer adapts attention-based processing to structured features.

This makes it suitable for modeling relationships among different numerical and categorical attributes.

### 8.2 Feature processing

The inference pipeline uses the saved model metadata to validate and prepare input features.

The model distinguishes between:

- Numerical features.
- Categorical features.

The prepared inputs are converted into tensors for neural inference.

### 8.3 Inference pipeline

```mermaid
flowchart TD
    A["Motor Claim Details"] --> B["Input Validation"]
    B --> C["Model Metadata"]
    C --> D["Numerical Feature Processing"]
    C --> E["Categorical Feature Processing"]
    D --> F["Tensor Preparation"]
    E --> F
    F --> G["FT-Transformer"]
    G --> H["PyTorch Inference"]
    H --> I["Model Score"]
    I --> J["Configured Threshold Evaluation"]
    J --> K["Structured Analytical Result"]
```

### 8.4 Implementation characteristics

The inference implementation includes:

- PyTorch neural network execution.
- Saved model checkpoint loading.
- Model metadata validation.
- Strict state-dictionary loading.
- Numerical and categorical feature preparation.
- CPU-based inference.
- Inference-mode execution.
- Model-scope validation.

### 8.5 Output interpretation

The model response can include:

- Model name.
- Model scope.
- Model score.
- Configured decision threshold.
- Threshold-exceeded indicator.
- Analytical signal.
- Unknown categorical features.
- Evaluation metadata.
- Human-review requirement.

**Important:** The model score is not presented as a calibrated probability of fraud. It is an analytical output that requires interpretation and verification.

### 8.6 Why use this model inside an agentic system?

The neural model is not responsible for deciding the complete investigation workflow.

It is a specialized tool that the DL Agent can invoke when suitable structured information is available.

This separation allows ClaimPilot to coordinate neural analysis with risk evaluation, semantic comparison, document analysis, and evidence verification.

---

## 09. Document and Evidence Intelligence

Insurance documents contain information that may not be represented in structured claim fields.

ClaimPilot incorporates a document-processing pipeline to convert supported documents into information that can be examined during an investigation.

### Supported formats

| Format | Processing approach |
|---|---|
| PDF | Text extraction and document processing |
| DOCX | Word document text extraction |
| PNG | Image processing and OCR |
| JPG/JPEG | Image processing and OCR |

### Document-processing technologies

| Technology | Responsibility |
|---|---|
| PyMuPDF | PDF processing |
| python-docx | DOCX extraction |
| Pillow | Image processing |
| pytesseract | Optical Character Recognition |
| Python | Processing orchestration |

### Processing stages

**1. File validation**

The document workflow checks supported extensions and relevant file signatures. DOCX documents are validated as ZIP-based archives.

**2. Text extraction**

Digital PDF and Word documents are processed to obtain their text content.

**3. OCR**

Image-based documents use OCR to make visible text available for subsequent processing.

**4. Insurance information extraction**

The extracted content is passed through insurance-oriented extraction logic to identify relevant information.

**5. Document classification**

The classification component identifies the document category and processing status.

**6. Evidence correlation**

The Evidence Agent compares eligible extracted fields against existing claim information.

### Evidence comparison

| Extracted field | Claim record field | Possible result |
|---|---|---|
| Policy number | Policy number | Match, mismatch, or not comparable |
| Claim number | Claim number | Match, mismatch, or not comparable |

### Why evidence correlation matters

Extracting information is only one part of document intelligence.

The next important step is understanding how that information relates to the existing claim record.

ClaimPilot therefore separates extraction from verification.

An extracted value is not automatically considered verified. A mismatch is an indication that the information needs investigation, not proof of fraud.

---

## 10. ClaimPilot Copilot

ClaimPilot includes a conversational AI assistant designed for motor insurance claims intelligence.

The Copilot uses Groq-hosted LLM inference to provide contextual assistance using available authenticated claim information.

### Conversational capabilities

- Explain available claim records.
- Interpret claim statuses.
- Explain configured risk indicators.
- Discuss claim information.
- Summarize available portfolio context.
- Answer questions about the application.
- Provide contextual assistance for selected claims.

### Context-aware request flow

```mermaid
flowchart TD
    A["Authenticated User"] --> B["Copilot Interface"]
    B --> C["Backend Authentication"]
    C --> D["Account-Scoped Claim Retrieval"]
    D --> E["Context Preparation"]
    E --> F["Recent Conversation Context"]
    F --> G["Groq LLM Inference"]
    G --> H["Response Validation"]
    H --> I["Contextual Copilot Response"]
```

### Context and safety controls

The implementation:

- Uses authenticated user identity.
- Restricts claim retrieval to the relevant user.
- Supports selected-claim context.
- Limits the number of recent claim records included.
- Includes recent conversation history within defined bounds.
- Uses structured account context.
- Instructs the assistant not to invent unavailable account information or expose private credentials.
- Does not give the Copilot authority to make final insurance decisions.

The Copilot is intended to help users understand information, not replace the underlying records or professional judgment.

---

## 11. Application and Data Architecture

ClaimPilot separates presentation, application services, orchestration, analytical components, and data infrastructure.

```mermaid
flowchart TB
    subgraph Presentation["Presentation Layer"]
        A["React 19"]
        B["Vite"]
        C["React Router"]
        D["Recharts"]
    end

    subgraph Identity["Identity and Authentication"]
        E["Supabase Auth"]
        F["JWT Verification"]
    end

    subgraph Application["Application Layer"]
        G["FastAPI"]
        H["Claim APIs"]
        I["Document APIs"]
        J["Copilot APIs"]
    end

    subgraph Agentic["Agentic AI Layer"]
        K["Investigation Planner"]
        L["Specialized Agents"]
        M["Observation and Execution State"]
    end

    subgraph Intelligence["Intelligence Layer"]
        N["Rule-Based Risk Engine"]
        O["FT-Transformer"]
        P["Sentence Transformers"]
        Q["OCR and Extraction"]
        R["Evidence Correlation"]
    end

    subgraph Generative["Generative AI"]
        S["Groq LLM Inference"]
    end

    subgraph Data["Data Infrastructure"]
        T["PostgreSQL"]
        U["Supabase Storage"]
    end

    A --> E
    A --> G
    B --> A
    C --> A
    D --> A

    E --> F
    F --> G

    G --> H
    G --> I
    G --> J
    H --> K
    I --> K
    J --> S

    K --> L
    L --> M
    L --> N
    L --> O
    L --> P
    L --> Q
    L --> R
    K <--> S

    G --> T
    G --> U
```

### Architectural responsibilities

| Layer | Responsibility |
|---|---|
| Presentation | User interface, navigation, dashboards, and visualizations |
| Authentication | User identity and protected request verification |
| Application | API endpoints, claim operations, document handling, and Copilot |
| Agentic orchestration | Investigation planning, tool selection, execution, and observations |
| Intelligence | Rule-based assessment, neural inference, semantic analysis, and document processing |
| Generative AI | Dynamic planning, report synthesis, and conversational responses |
| Data | Persistent relational records and document storage |

---

## 12. Technology Stack

ClaimPilot brings together modern frontend engineering, backend development, Agentic AI, Deep Learning, document processing, and managed data infrastructure.

### Frontend

| Technology | Role |
|---|---|
| React 19 | Component-based application interface |
| Vite 8 | Development server and production build system |
| JavaScript ES Modules | Frontend application logic |
| React Router DOM 7 | Client-side navigation |
| Recharts 3 | Data visualization and chart components |
| Lucide React | Interface iconography |
| Supabase JS 2 | Supabase client integration |
| CSS | Application styling |
| Oxlint | Code linting |

### Backend

| Technology | Role |
|---|---|
| Python | Backend programming language |
| FastAPI | API framework |
| Uvicorn | ASGI application server |
| Pydantic | Data validation and structured schemas |
| pydantic-settings | Application configuration |
| SQLAlchemy | Database ORM |
| psycopg | PostgreSQL connectivity |
| python-multipart | Multipart file uploads |
| python-dotenv | Environment configuration |
| httpx | HTTP client and testing support |
| pytest | Automated testing |

### Agentic AI and Generative AI

| Technology | Role |
|---|---|
| Groq API | Hosted LLM inference |
| Groq Python SDK | Python integration |
| Large Language Models | Planning, synthesis, and conversational intelligence |
| Structured JSON decisions | Validated planner decisions |
| Tool allowlisting | Controlled specialist execution |
| Deterministic fallback | Alternative operation-selection mechanism |
| Bounded replanning | Controlled agentic execution |
| Context summarization | Focused investigation observations |

### Deep Learning and NLP

| Technology | Role |
|---|---|
| PyTorch | Neural network implementation and inference |
| FT-Transformer | Structured motor claim analysis |
| Transformers | Transformer ecosystem |
| Sentence Transformers | Semantic embedding generation |
| all-MiniLM-L6-v2 | Text similarity model |
| Accelerate | Deep Learning ecosystem support |
| NumPy | Numerical computation |

### Document intelligence

| Technology | Role |
|---|---|
| PyMuPDF | PDF processing |
| python-docx | Word document extraction |
| Pillow | Image processing |
| pytesseract | OCR |
| Python | Document-processing orchestration |

### Data and infrastructure

| Technology | Role |
|---|---|
| Supabase | Managed application data platform |
| PostgreSQL | Relational database |
| Supabase Auth | Authentication |
| Supabase Storage | File storage |
| Row Level Security | Database-level access restrictions |
| Vercel | Frontend hosting |
| Git | Version control |
| GitHub | Source code hosting |

---

## 13. API Architecture

ClaimPilot uses modular FastAPI routers to expose its application functionality.

### Main API routes

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application status |
| GET | `/api/health` | Backend and service health |
| GET | `/api/auth/me` | Authenticated user identity |
| GET | `/api/dashboard` | Account-scoped dashboard summary |
| POST | `/api/claims/` | Create a claim |
| GET | `/api/claims/` | List and filter claims |
| GET | `/api/claims/{claim_id}` | Retrieve claim details |
| PUT | `/api/claims/{claim_id}/motor-details` | Update motor details |
| POST | `/api/claims/{claim_id}/analyze` | Execute rule-based assessment |
| GET | `/api/ai/status` | AI component status |
| POST | `/api/ai/claims/{claim_id}/review` | AI-assisted claim review |
| POST | `/api/ai/claims/{claim_id}/model-assessment` | Structured neural assessment |
| GET | `/api/semantic/claims/{claim_id}/similarity` | Retrieve similar claims |
| GET | `/api/agentic/status` | Agentic system status |
| POST | `/api/agentic/claims/{claim_id}/investigate` | Execute agentic investigation |
| GET | `/api/copilot/status` | Copilot availability |
| POST | `/api/copilot/chat` | Conversational AI interaction |

The document router also exposes document-management and processing operations.

### Interactive API documentation

FastAPI generates OpenAPI documentation for the application.

When running locally:

`http://127.0.0.1:8000/docs`

---

## 14. Security and Responsible AI

Insurance information requires careful handling. ClaimPilot incorporates authentication and access-control mechanisms into its application architecture.

### Authentication

Supabase Auth establishes user identity, and the backend verifies authenticated requests using JWT-based authentication.

### Account-scoped access

Claim-related queries are scoped to the authenticated user.

This is particularly important for:

- Claim retrieval and updates.
- Dashboard summaries.
- Semantic comparison candidates.
- Investigation context.
- Copilot information.
- Document access.

### Database protection

Supabase PostgreSQL supports Row Level Security policies to restrict access to database records.

### Credential protection

Private service credentials must remain in backend environment variables.

Frontend environment variables should contain only values intended to be exposed to the browser, such as the Supabase project URL and publishable key.

### Responsible AI principles

| Component | Interpretation |
|---|---|
| Rule-based risk score | Investigation-priority indicator, not fraud probability |
| FT-Transformer score | Uncalibrated model output, not a definitive conclusion |
| Semantic similarity | Related textual descriptions, not proof of duplicate claims |
| OCR output | Extracted text requiring verification |
| Evidence mismatch | Verification requirement, not proof of wrongdoing |
| LLM report | AI-generated analytical summary requiring review |
| Agent execution | Bounded analytical operations, not autonomous claim adjudication |

**Human oversight is mandatory.** Claim approval, rejection, fraud determinations, and other consequential insurance decisions remain the responsibility of authorized professionals.

---

## 15. Repository Structure

The project is organized into frontend, backend, database migrations, and testing components.

```text
ClaimPilot/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── lib/
│   │   │   ├── api.js
│   │   │   └── supabase.js
│   │   ├── assets/
│   │   └── ...
│   ├── package.json
│   ├── vite.config.js
│   └── ...
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   └── claim_investigation.py
│   │   │
│   │   ├── api/
│   │   │   ├── claims.py
│   │   │   ├── documents.py
│   │   │   ├── ai.py
│   │   │   ├── semantic.py
│   │   │   ├── agentic.py
│   │   │   ├── copilot.py
│   │   │   └── reviews.py
│   │   │
│   │   ├── intelligence/
│   │   │   ├── ai/
│   │   │   ├── classification/
│   │   │   ├── deep_learning/
│   │   │   ├── extraction/
│   │   │   ├── ocr/
│   │   │   ├── risk/
│   │   │   └── semantic/
│   │   │
│   │   ├── models/
│   │   │   ├── ft_transformer.py
│   │   │   └── artifacts/
│   │   │
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── core/
│   │   ├── database/
│   │   └── main.py
│   │
│   └── requirements.txt
│
├── supabase/
│   └── migrations/
│
├── tests/
│
├── .gitignore
└── README.md
```

This is a representative overview of the major components rather than an exhaustive listing of every file.

---

## 16. Getting Started

### Prerequisites

Install the following tools:

- Git
- Node.js and npm
- Python and pip
- A Supabase project
- A Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Ayushcodes-hub/ClaimPilot.git
cd ClaimPilot
```

### 2. Install frontend dependencies

```bash
cd frontend
npm install
```

### 3. Configure the frontend

Create a `.env.local` file inside the `frontend` directory.

```env
VITE_API_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=YOUR_SUPABASE_PROJECT_URL
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
```

### 4. Start the frontend

```bash
npm run dev
```

The Vite development server is normally available at:

`http://localhost:5173`

### 5. Build the frontend

```bash
npm run build
```

### 6. Run frontend linting

```bash
npm run lint
```

### 7. Create a Python virtual environment

From the repository root:

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 8. Install backend dependencies

```bash
pip install -r backend/requirements.txt
```

### 9. Configure backend services

Configure the backend with the appropriate database, Supabase, Groq, application security, and CORS settings.

Use the configuration names defined by the backend settings implementation.

### 10. Start the backend

From the repository root:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

### 11. Explore the API

Open:

`http://127.0.0.1:8000/docs`

---

## 17. Configuration

### Frontend variables

| Variable | Description |
|---|---|
| `VITE_API_URL` | Backend API base URL |
| `VITE_SUPABASE_URL` | Supabase project URL |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Supabase publishable key |

### Backend configuration

Backend configuration includes the following categories:

| Configuration | Purpose |
|---|---|
| Groq API key | LLM inference access |
| Groq model | Configured language model |
| Supabase URL | Supabase project connection |
| Authentication configuration | JWT verification and identity |
| Database URL | Database connectivity |
| CORS origins | Permitted frontend origins |
| Application security settings | Runtime and security configuration |

The exact backend environment variable names are defined by the application's configuration module.

**Never commit private API keys, database credentials, Supabase service-role keys, or `.env` files to source control.**

---

## 18. Engineering and Reliability

ClaimPilot incorporates controls designed to make its investigation workflow more predictable and inspectable.

### Input validation

Pydantic schemas validate structured API requests and data.

### Model validation

The neural inference implementation checks model metadata and uses strict checkpoint loading.

### Document validation

Supported document types and relevant file signatures are checked before processing.

### Agent execution controls

- Explicit tool allowlisting.
- Maximum investigation-step limit.
- Completed-operation tracking.
- Eligibility validation.
- Structured planner decisions.
- Deterministic fallback.
- Error isolation.
- Execution observations.
- Mandatory human review.

### Testing support

The backend dependency configuration includes `pytest` and `httpx`, supporting automated testing and HTTP-level application tests.

These controls are important because an Agentic AI system must be designed not only to perform useful operations, but also to constrain and inspect how those operations are performed.

---

## 19. Future Development

ClaimPilot provides a foundation for further work in intelligent insurance investigation.

The following are potential extensions, not claims of already implemented functionality.

### Advanced Agentic AI

- Additional specialized investigation agents.
- Richer agent collaboration.
- More advanced planning strategies.
- Persistent investigation state.
- Detailed execution observability.
- Human approval checkpoints.
- Comprehensive investigation audit trails.

### Advanced Deep Learning

- More extensive model evaluation.
- Improved feature engineering.
- Model calibration.
- Explainability techniques.
- Broader motor claim evaluation datasets.
- Additional domain-specific neural architectures.

### Document and multimodal intelligence

- Improved OCR and document understanding.
- Cross-document reconciliation.
- Accident image analysis.
- Multimodal evidence processing.
- More comprehensive extraction validation.

### Retrieval and knowledge systems

- Retrieval-Augmented Generation.
- Insurance-domain knowledge retrieval.
- Knowledge graphs connecting claims, policies, vehicles, and documents.
- Improved evidence traceability.

### Operational intelligence

- More detailed investigation analytics.
- Agent execution monitoring.
- Case audit histories.
- Investigation performance metrics.
- Collaborative review workflows.

---

## 20. Frequently Asked Questions

### What is ClaimPilot?

ClaimPilot is an Agentic AI-powered motor insurance claims investigation and intelligence platform.

### Why is ClaimPilot an Agentic AI system?

Its architecture includes specialized agents, dynamic planning, approved tool execution, observations, bounded replanning, and structured report generation.

### How many agent roles are included?

The investigation architecture defines eight roles: Intake, Planning, Risk, DL, Similarity, Document, Evidence, and Groq Investigation.

### Does ClaimPilot use Deep Learning?

Yes. It includes an FT-Transformer implementation using PyTorch for structured motor claim analysis.

### What is the role of Groq?

Groq provides LLM inference for investigation planning, report synthesis, and conversational Copilot interactions.

### Why are different intelligence engines used?

Different information types require different processing methods. Structured data, natural language, documents, and evidence comparisons are handled by specialized components.

### Does ClaimPilot automatically declare a claim fraudulent?

No. Its analytical outputs are investigation-support signals. They are not independent proof of fraud or automatic adjudication.

### What does the Similarity Agent do?

It uses Sentence Transformers to identify semantically related claim descriptions for further examination.

### What does the Evidence Agent do?

It compares eligible information extracted from supporting documents with corresponding claim record fields.

### Is human review required?

Yes. Human review remains mandatory for the investigation workflow and consequential insurance decisions.

---

## 21. Documentation and Resources

The following official documentation provides further information about the technologies used in ClaimPilot.

| Technology | Documentation |
|---|---|
| React | https://react.dev/ |
| Vite | https://vite.dev/ |
| React Router | https://reactrouter.com/ |
| FastAPI | https://fastapi.tiangolo.com/ |
| PyTorch | https://pytorch.org/docs/ |
| Hugging Face Transformers | https://huggingface.co/docs/transformers/ |
| Sentence Transformers | https://sbert.net/ |
| Groq | https://console.groq.com/docs |
| Supabase | https://supabase.com/docs |
| PostgreSQL | https://www.postgresql.org/docs/ |
| Recharts | https://recharts.org/ |
| Vercel | https://vercel.com/docs |
| PyMuPDF | https://pymupdf.readthedocs.io/ |
| python-docx | https://python-docx.readthedocs.io/ |
| Pillow | https://pillow.readthedocs.io/ |
| pytest | https://docs.pytest.org/ |

---

<p align="center">
  <a href="https://claimpilot-xi.vercel.app/">
    <img src="https://img.shields.io/badge/OPEN%20CLAIMPILOT-LIVE%20APPLICATION-2563EB?style=for-the-badge&logo=vercel&logoColor=white" alt="Open ClaimPilot"/>
  </a>
</p>

<h3 align="center">ClaimPilot</h3>

<p align="center">
  <strong>Agentic AI for Intelligent Insurance Investigation</strong>
  <br/>
  Plan. Investigate. Correlate. Explain.
  <br/><br/>
  Turning fragmented insurance information into structured, evidence-driven investigation intelligence.
</p>

<p align="center">
  Built with Agentic AI, Generative AI, Deep Learning, and modern software engineering.
</p>

---

**Project repository:** https://github.com/Ayushcodes-hub/ClaimPilot

**Live application:** https://claimpilot-xi.vercel.app/
