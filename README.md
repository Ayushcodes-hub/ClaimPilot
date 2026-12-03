# ClaimPilot — AI-Powered Insurance Claims Intelligence Platform

<p align="center">
  <strong>Intelligent Claims. Explainable Risk. Evidence-Driven Decisions.</strong>
</p>

<p align="center">
  An AI-assisted insurance claims intelligence platform combining rule-based risk assessment, document intelligence, semantic similarity, deep learning, agentic investigation, and human-led claim review.
</p>

<p align="center">
  <a href="https://github.com/Ayushcodes-hub/ClaimPilot">
    <img src="https://img.shields.io/badge/GitHub-ClaimPilot-181717?style=for-the-badge&logo=github" alt="GitHub Repository"/>
  </a>
  <img src="https://img.shields.io/badge/Frontend-React%2019-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React"/>
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/AI-Groq%20%7C%20Transformers-orange?style=for-the-badge" alt="AI"/>
  <img src="https://img.shields.io/badge/Database-PostgreSQL%20%7C%20Supabase-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase"/>
</p>

---

## Table of Contents

- [1. Introduction](#1-introduction)
- [2. Vision and Objectives](#2-vision-and-objectives)
- [3. The Problem](#3-the-problem)
- [4. The ClaimPilot Solution](#4-the-claimpilot-solution)
- [5. Core Capabilities](#5-core-capabilities)
- [6. Platform Modules](#6-platform-modules)
- [7. Artificial Intelligence and Machine Learning](#7-artificial-intelligence-and-machine-learning)
- [8. Agentic AI Investigation](#8-agentic-ai-investigation)
- [9. Document Intelligence Pipeline](#9-document-intelligence-pipeline)
- [10. Human Review and Decision Governance](#10-human-review-and-decision-governance)
- [11. System Architecture](#11-system-architecture)
- [12. Technology Stack](#12-technology-stack)
- [13. Repository Structure](#13-repository-structure)
- [14. Application Workflow](#14-application-workflow)
- [15. Database and Data Management](#15-database-and-data-management)
- [16. Authentication and Security](#16-authentication-and-security)
- [17. API Reference](#17-api-reference)
- [18. Installation and Local Setup](#18-installation-and-local-setup)
- [19. Environment Configuration](#19-environment-configuration)
- [20. Running the Application](#20-running-the-application)
- [21. Model Artifacts](#21-model-artifacts)
- [22. Deployment Architecture](#22-deployment-architecture)
- [23. Testing and Quality Assurance](#23-testing-and-quality-assurance)
- [24. Responsible AI and Explainability](#24-responsible-ai-and-explainability)
- [25. Performance and Scalability Considerations](#25-performance-and-scalability-considerations)
- [26. Limitations and Scope](#26-limitations-and-scope)
- [27. Future Development Roadmap](#27-future-development-roadmap)
- [28. Contributing](#28-contributing)
- [29. Security Reporting](#29-security-reporting)
- [30. License](#30-license)
- [31. Acknowledgements](#31-acknowledgements)

---

# 1. Introduction

**ClaimPilot** is an AI-assisted insurance claims intelligence platform designed to help insurance professionals understand, investigate, assess, and review insurance claims through a unified digital workspace.

Traditional insurance claim assessment involves collecting information from multiple sources, reviewing policy and incident details, examining supporting documents, identifying discrepancies, assessing risk, and making decisions based on available evidence.

These processes can become time-consuming and difficult to manage when information is distributed across multiple documents, systems, and workflows.

ClaimPilot brings several of these activities into one integrated platform.

It combines:

- Explainable, deterministic claim-risk assessment.
- AI-assisted claim review.
- Semantic similarity analysis.
- Structured deep-learning inference.
- Intelligent document extraction.
- Insurance document classification.
- Evidence correlation.
- Bounded agentic investigation.
- Human review workflows.
- Claim portfolio analytics.
- Authenticated, user-scoped data access.

The platform is designed around an important principle:

> Artificial intelligence should support insurance professionals, not replace their responsibility to make informed decisions.

ClaimPilot therefore treats automated assessments as investigative assistance. Its AI outputs are presented with supporting context, limitations, and human-verification requirements.

## Project Repository

**Repository:** https://github.com/Ayushcodes-hub/ClaimPilot

---

# 2. Vision and Objectives

## Vision

To create a unified insurance claims intelligence environment in which structured data, supporting documents, machine learning, and human expertise work together to make claim investigation more organized, explainable, and efficient.

## Primary Objectives

1. **Centralize claim information:** Provide a unified workspace for claim records, claimant information, policy details, documents, and claim statuses.

2. **Improve investigation prioritization:** Identify missing information, unusual claim characteristics, and potential inconsistencies using explainable risk indicators.

3. **Automate document understanding:** Extract useful information from uploaded insurance documents and suggest relevant document categories.

4. **Introduce intelligent comparison:** Identify semantically similar claims within the same insurance category.

5. **Apply machine learning responsibly:** Use a structured FT-Transformer model for motor insurance claim analysis, with explicit model-scope restrictions.

6. **Coordinate multiple AI capabilities:** Combine specialist investigation stages into a bounded agentic workflow.

7. **Preserve human authority:** Provide review checklists, evidence references, notes, decision rationales, and explicit human-review requirements.

8. **Protect user data:** Apply verified authentication, user-level ownership checks, and PostgreSQL authorization context.

---

# 3. The Problem

Insurance claims processing involves multiple interconnected activities.

A typical investigation may require an insurance professional to:

- Verify claimant identity.
- Examine policy information.
- Understand the reported incident.
- Review the claimed amount.
- Examine supporting documents.
- Compare information across records.
- Identify missing or inconsistent information.
- Assess investigation priority.
- Prepare a review recommendation.
- Record the reasoning behind the final decision.

When these activities are performed using disconnected tools, several operational challenges can arise.

| Challenge | Operational impact |
|---|---|
| Fragmented claim information | Difficulties understanding the complete claim |
| Manual document examination | Time-consuming information extraction |
| Inconsistent documentation | Greater difficulty identifying discrepancies |
| Limited claim comparison | Relevant historical patterns may be overlooked |
| Unstructured investigation | Difficulties maintaining consistent review procedures |
| Unexplained risk indicators | Reduced transparency and trust |
| Poorly recorded decisions | Difficulties reconstructing review reasoning |

ClaimPilot addresses these challenges by connecting claim management, intelligence services, document processing, and human review in one application.

---

# 4. The ClaimPilot Solution

ClaimPilot follows a layered approach to insurance claims intelligence.

### Layer 1 — Claim Management

Stores and organizes claim records, including claimant information, insurance type, policy details, incident dates, claimed amounts, and claim descriptions.

### Layer 2 — Explainable Risk Assessment

Evaluates structured claim information using deterministic rules and generates preliminary risk indicators with supporting reasons.

### Layer 3 — Document Intelligence

Processes supported document formats, extracts readable content, identifies insurance-related information, and suggests document classifications.

### Layer 4 — Semantic Intelligence

Uses a pretrained sentence-transformer model to identify semantically similar claims.

### Layer 5 — Deep Learning

Uses a structured FT-Transformer model for motor insurance claim assessment when the necessary structured features and model artifacts are available.

### Layer 6 — AI-Assisted Investigation

Combines relevant investigation outputs and AI-generated reasoning into a structured investigative workflow.

### Layer 7 — Human Governance

Allows an authenticated reviewer to examine evidence, complete verification checklists, record notes, and document review outcomes.

---

# 5. Core Capabilities

| Capability | Description |
|---|---|
| Claim management | Create, retrieve, filter, and analyze claims |
| Claim portfolio overview | View claim counts, values, and review indicators |
| Risk intelligence | Generate rule-based risk scores and explanations |
| AI claim review | Combine investigation context with LLM-generated analysis |
| Semantic comparison | Find similar claims using sentence embeddings |
| Structured model assessment | Run the motor-claim FT-Transformer |
| Document upload | Accept PDF, DOCX, PNG, and JPG files |
| OCR and extraction | Extract readable information from supported documents |
| Document classification | Suggest insurance document categories |
| Evidence correlation | Compare eligible extracted information against claim fields |
| Agentic investigation | Coordinate bounded specialist investigation steps |
| Human review | Maintain structured reviewer checklists and outcomes |
| ClaimPilot Copilot | Provide conversational claim assistance |
| Analytics | Present claim portfolio information and visualizations |
| Authentication | Verify Supabase-issued JWT access tokens |
| Private storage | Store uploaded documents in private Supabase Storage |

---

# 6. Platform Modules

The frontend organizes the workspace into four major navigation groups.

## 6.1 Discover ClaimPilot

An introductory area designed to help users understand the platform and its capabilities.

## 6.2 Workspace

### Overview

The central dashboard provides a high-level view of the user's claims portfolio.

It includes:

- Total claims.
- Pending reviews.
- Flagged claims.
- Processed claims.
- Total claim value.
- Claim status information.
- Risk indicators.
- Portfolio visualizations.

### Claims

The claims workspace supports:

- Creating new claim records.
- Viewing claim details.
- Identifying claim references.
- Reviewing claimant information.
- Viewing insurance categories.
- Examining claimed amounts.
- Viewing risk scores and risk levels.
- Filtering claims by insurance type.
- Filtering by status.
- Filtering by risk level.
- Updating motor-specific claim information.
- Re-running claim-risk analysis.

The currently implemented insurance claim types include:

- Motor insurance.
- Health insurance.

### Documents

The document workspace provides:

- Document uploads.
- Document listing.
- Claim-to-document association.
- Document processing status.
- Classification information.
- Relevance information.
- Document metadata.
- Private download links.
- Human-verification indicators.

Supported file extensions:

| File type | Extension |
|---|---|
| Portable Document Format | `.pdf` |
| Microsoft Word | `.docx` |
| Portable Network Graphics | `.png` |
| JPEG image | `.jpg`, `.jpeg` |

## 6.3 Intelligence

### Risk Intelligence

The risk engine evaluates claim information through deterministic rules.

It considers factors such as:

- Missing claim information.
- Invalid or unusual monetary values.
- Claim characteristics.
- Relevant date information.
- Other configured investigation indicators.

The output includes:

- Risk score.
- Risk level.
- Supporting reasons.
- Review-required indicators.

The risk score is an investigation-priority indicator, not a calibrated fraud probability.

### AI Review

The AI review module combines multiple sources of information:

1. Claim information.
2. Rule-based risk assessment.
3. Similar-claim analysis.
4. Structured deep-learning model output.
5. Investigation context.
6. Groq-powered language-model reasoning.

The module returns a structured review response.

It also preserves the distinction between:

- A completed analysis.
- An unavailable analysis component.
- An insufficient-data condition.
- A model output requiring verification.

### AI Agent

The AI Agent provides a bounded investigation workflow for motor insurance claims.

It coordinates specialist investigation capabilities and generates an evidence-oriented result.

### Analytics

The analytics area provides claim portfolio visualizations and quantitative summaries through the React dashboard.

### ClaimPilot Copilot

ClaimPilot Copilot is the conversational assistant inside the insurance claims intelligence platform.

It is designed to help authenticated users understand their available claim records, claim statuses, risk indicators, documents, and portfolio information.

The backend exposes a dedicated conversational endpoint and integrates with Groq.

## 6.4 Governance

### Review Center

The Review Center supports structured human examination of claims.

It includes:

- Review queue.
- Claim-specific review records.
- Verification checklist.
- Reviewer notes.
- Evidence references.
- Review history.
- Review outcomes.
- Decision rationale.
- Review completion status.

### Audit and Compliance

The frontend includes an Audit & Compliance workspace entry for governance-oriented workflows.

The existence of this navigation area should not be interpreted as a claim of a certified regulatory audit system.

### Insurance Resources

Provides an application workspace for insurance-related reference material.

### Settings

Provides the application settings area.

---

# 7. Artificial Intelligence and Machine Learning

ClaimPilot combines multiple intelligence techniques rather than relying on a single AI model.

This is important because claim assessment involves different types of problems:

- Structured numerical analysis.
- Text understanding.
- Document extraction.
- Similarity comparison.
- Risk prioritization.
- Natural-language reasoning.
- Evidence verification.

Different techniques are better suited to different tasks.

## 7.1 Rule-Based Risk Engine

**Implementation:** `backend/app/intelligence/risk/engine.py`

The risk engine uses deterministic Python logic.

It evaluates claim characteristics and generates an explainable assessment.

Its output contains:

- `risk_score`
- `risk_level`
- `risk_reasons`
- `review_required`

The engine is intentionally separate from the deep-learning model.

A deterministic risk rule can explain why an indicator was generated, whereas a machine-learning score requires model-specific interpretation.

The engine is not a trained fraud-detection model and its score must not be interpreted as a probability of fraud.

## 7.2 Semantic Similarity Engine

**Implementation:** `backend/app/intelligence/semantic/engine.py`

**Model:** `sentence-transformers/all-MiniLM-L6-v2`

The semantic engine uses Sentence Transformers to convert claim descriptions into numerical vector representations.

The general process is:

1. Extract the relevant claim text.
2. Prepare a normalized text representation.
3. Load the pretrained embedding model.
4. Generate sentence embeddings.
5. Normalize embeddings.
6. Calculate cosine similarity.
7. Rank matching claims.
8. Return the highest-ranked matches.

The similarity score is based on:

\[
\operatorname{Similarity}(A,B)
=
\frac{A \cdot B}
{\|A\|\|B\|}
\]

The engine compares claims within the same insurance category.

### Important Interpretation

Semantic similarity identifies related language and meaning.

It does not establish:

- Fraud.
- Claim validity.
- Intentional misrepresentation.
- Causation.
- A probability of fraudulent activity.

Similarity results are investigative context and require human interpretation.

## 7.3 Structured Deep-Learning Model

**Architecture:** FT-Transformer

**Implementation:** `backend/app/intelligence/deep_learning/`

ClaimPilot contains a structured deep-learning inference pipeline based on an FT-Transformer architecture.

FT-Transformer is designed to process tabular information using transformer-based feature representations.

The implementation supports:

- Numerical feature processing.
- Categorical feature processing.
- Metadata validation.
- Feature preprocessing.
- Model construction.
- Checkpoint loading.
- Strict state-dictionary validation.
- CPU inference.
- Threshold-based signal generation.

### Model Scope

The current trained model is specifically scoped to:

`motor_insurance_claims_only`

Health insurance claims are deliberately excluded from this model's prediction scope.

### Model Artifacts

The inference pipeline expects:

```text
backend/
└── app/
    └── models/
        └── artifacts/
            ├── claimpilot_ft_transformer.pt
            └── claimpilot_model_metadata.json
```

### Inference Process

1. Validate the insurance category.
2. Check whether the claim is a motor claim.
3. Validate the structured motor details.
4. Load the model checkpoint and metadata.
5. Validate model metadata.
6. Preprocess numerical and categorical features.
7. Construct PyTorch tensors.
8. Execute inference using `torch.inference_mode()`.
9. Apply the configured decision threshold.
10. Return a structured model result.

The inference implementation uses CPU execution.

### Model Interpretation

The returned model score is explicitly identified as an uncalibrated model score, not a probability of fraud.

The model output is intended to provide an additional review signal.

It does not independently approve or reject an insurance claim.

## 7.4 LLM-Powered Claim Review

**Provider:** Groq

**Python integration:** `groq`

The AI review module combines claim details with structured investigation outputs.

Its context can include:

- Claim information.
- Rule-based risk assessment.
- Similar-claim results.
- Structured model analysis.
- Component availability.
- Investigation errors and limitations.

This helps the language model produce an analysis that is grounded in available claim context rather than operating without relevant information.

The configured default model is:

`openai/gpt-oss-20b`

The actual model used can be configured through the environment.

## 7.5 Multiple Intelligence Approaches

| Intelligence component | Technique | Primary purpose |
|---|---|---|
| Risk engine | Deterministic rules | Explainable investigation prioritization |
| Semantic engine | Sentence embeddings | Similar-claim discovery |
| Document classifier | Semantic and lexical evidence | Insurance document categorization |
| Deep-learning model | FT-Transformer | Structured motor-claim assessment |
| AI reviewer | Large language model | Contextual claim review |
| Agentic investigation | Bounded specialist orchestration | Coordinated investigation |

These components are separate and have different output semantics.

---

# 8. Agentic AI Investigation

ClaimPilot includes a bounded, evidence-driven agentic investigation workflow.

**Implementation:** `backend/app/agents/claim_investigation.py`

The workflow is exposed through:

`POST /api/agentic/claims/{claim_id}/investigate`

The current implementation is a motor-insurance investigation pilot.

## 8.1 Investigation Specialists

The configured investigation system identifies the following specialists:

| Specialist | Responsibility |
|---|---|
| Intake Agent | Establishes the investigation context |
| Planning Agent | Organizes the investigation workflow |
| Risk Agent | Evaluates rule-based risk indicators |
| DL Agent | Retrieves structured model assessment |
| Similarity Agent | Examines related claims |
| Document Agent | Examines available document information |
| Evidence Agent | Correlates eligible evidence |
| Groq Investigation Agent | Produces the investigation report |

## 8.2 Bounded Investigation

The implementation defines a maximum investigation-step limit:

`MAX_AGENT_STEPS = 8`

The planning approach is designed around bounded dynamic replanning with fallback behavior.

This is important because an investigation workflow should have defined execution limits rather than allowing unrestricted agent execution.

## 8.3 Evidence Correlation

The investigation system examines document classification and relevance before comparing extracted information against claim information.

For example, it can examine:

- Policy number.
- Claim number.
- Document classification.
- Claim insurance category.
- Extracted insurance information.

Documents that are unclassified, ambiguous, or incompatible with the claim category are not treated as verified supporting evidence.

The investigation result preserves human-verification requirements.

## 8.4 Investigation Restrictions

- The current agentic investigation endpoint supports motor insurance claims only.
- Investigation outputs are not final insurance decisions.
- AI-generated conclusions require review.
- Document extraction does not establish document authenticity.
- Model signals are not automatically equivalent to fraud findings.

---

# 9. Document Intelligence Pipeline

Document intelligence is a major part of ClaimPilot.

**Implementation:** `backend/app/api/documents.py`

The document pipeline combines file validation, OCR/text extraction, insurance information extraction, semantic classification, relevance assessment, and private document storage.

## 9.1 Supported Formats

- PDF.
- DOCX.
- PNG.
- JPG.
- JPEG.

## 9.2 Secure File Validation

The upload implementation includes multiple checks:

- Supported file extension validation.
- File signature verification for PDF and image formats.
- DOCX ZIP archive validation.
- DOCX entry-count restrictions.
- DOCX expanded-size restrictions.
- Compression-ratio checks.
- Empty-file rejection.
- Configurable upload-size restrictions.

The default maximum upload size is 15 MB.

## 9.3 Text Extraction

The document pipeline uses:

- PyMuPDF.
- python-docx.
- Pillow.
- pytesseract.

The objective is to obtain readable text from supported document formats.

For image-based content, OCR availability is important. The OCR implementation may require a compatible Tesseract system installation in the deployment environment.

If text extraction is incomplete or unavailable, the processing workflow preserves warnings and review requirements.

## 9.4 Insurance Information Extraction

The insurance extraction module attempts to identify useful structured information from extracted text.

Examples include:

- Policy numbers.
- Claim numbers.
- Dates.
- Monetary values.

Extracted values are not automatically treated as verified facts.

## 9.5 Document Classification

The classification module uses:

`sentence-transformers/all-MiniLM-L6-v2`

It combines semantic similarity with explicit category-specific textual evidence.

The implemented category prototypes include:

- Health.
- Motor.
- Property.
- Travel.
- Life.
- Other.

The classification approach also considers ambiguous or insufficient evidence rather than forcing a category when evidence is not reliable.

### Classification Principle

A high similarity score alone should not be treated as definitive proof of a document category.

The classifier uses supporting lexical evidence and conservative classification conditions.

## 9.6 Document Relevance

A document can be classified but still be unsuitable as evidence for a particular claim.

ClaimPilot therefore separates classification from relevance.

For an associated claim, the system evaluates whether the detected document category is compatible with the claim's insurance type.

Possible relevance states include:

- `unassigned`
- `unclassified`
- `ambiguous`
- `classification_review`
- `category_mismatch`
- `potentially_relevant`

A category match means the document may be relevant; it does not prove authenticity or correctness.

## 9.7 Private Document Storage

The document service integrates with Supabase Storage.

Uploaded objects use a user-scoped storage path:

```text
<user_id>/<claim_id>/<stored_filename>
```

Unassigned documents use an `unassigned` folder.

The implementation supports:

- Private object uploads.
- Authenticated object access.
- Short-lived signed download links.
- Document metadata persistence.
- SHA-256 file hashes.
- Cleanup when certain upload or persistence operations fail.

Download URLs are generated through the backend rather than treating uploaded documents as publicly accessible files.

---

# 10. Human Review and Decision Governance

ClaimPilot is designed around human-supervised claim assessment.

**Implementation:** `backend/app/api/reviews.py`

The human review module provides a structured workflow for recording review activity.

## 10.1 Review Checklist

The implemented verification checklist includes:

- Identity verified.
- Policy verified.
- Incident date verified.
- Vehicle details verified.
- Documents checked.
- Discrepancies assessed.

Vehicle details are required for the motor-specific review workflow.

## 10.2 Review Information

A review record can contain:

- Claim identifier.
- Reviewer identity.
- Reviewer name.
- Reviewer email.
- Reviewer role.
- Assigned reviewer information.
- Review status.
- Verification checklist.
- Notes.
- Evidence references.
- Review outcome.
- Decision rationale.
- Review history.
- Start and completion timestamps.

## 10.3 Review Outcomes

The backend defines the following review actions:

| Action | Purpose |
|---|---|
| `save` | Save review progress |
| `request_information` | Request additional information |
| `return_for_verification` | Return information for verification |
| `escalate` | Escalate the claim |
| `recommend_approval` | Record an approval recommendation |
| `recommend_rejection` | Record a rejection recommendation |
| `complete_review` | Complete the review workflow |

Certain decision-oriented actions require a written rationale.

## 10.4 Governance Philosophy

ClaimPilot does not treat a model score or LLM-generated statement as a substitute for a human decision.

A responsible claims workflow should retain:

- The evidence examined.
- The information that remains uncertain.
- The reason for an investigation signal.
- The reviewer responsible for the assessment.
- The rationale behind the recorded outcome.

---

# 11. System Architecture

ClaimPilot follows a frontend/backend architecture with external authentication, database, storage, and AI services.

## 11.1 High-Level Architecture

```mermaid
flowchart TB
    USER["Authenticated User"]

    subgraph FRONTEND["Frontend — React 19 + Vite"]
        UI["ClaimPilot Workspace"]
        DASH["Dashboard and Analytics"]
        CLAIMS["Claims Management"]
        DOCS["Document Workspace"]
        INTEL["Risk and AI Intelligence"]
        REVIEW["Human Review Center"]
        COPILOT["ClaimPilot Copilot"]
    end

    subgraph BACKEND["Backend — FastAPI"]
        API["REST API Layer"]
        AUTH["JWT Authentication"]
        CLAIM["Claim Services"]
        RISK["Rule-Based Risk Engine"]
        DOCINT["Document Intelligence"]
        SEM["Semantic Similarity"]
        DL["FT-Transformer Inference"]
        AGENT["Agentic Investigation"]
        HUMAN["Human Review Services"]
        LLM["AI Review and Copilot"]
    end

    subgraph EXTERNAL["External Services"]
        SUPA["Supabase Auth"]
        DB[("PostgreSQL")]
        STORAGE["Private Supabase Storage"]
        GROQ["Groq API"]
        HF["Hugging Face Model Repository"]
    end

    USER --> UI
    UI --> DASH
    UI --> CLAIMS
    UI --> DOCS
    UI --> INTEL
    UI --> REVIEW
    UI --> COPILOT

    DASH --> API
    CLAIMS --> API
    DOCS --> API
    INTEL --> API
    REVIEW --> API
    COPILOT --> API

    API --> AUTH
    AUTH --> SUPA
    API --> CLAIM
    API --> RISK
    API --> DOCINT
    API --> SEM
    API --> DL
    API --> AGENT
    API --> HUMAN
    API --> LLM

    CLAIM --> DB
    HUMAN --> DB
    RISK --> DB
    DOCINT --> STORAGE
    SEM --> HF
    DL --> DL
    LLM --> GROQ
    AGENT --> RISK
    AGENT --> SEM
    AGENT --> DOCINT
    AGENT --> DL
    AGENT --> GROQ
```

## 11.2 Frontend Responsibilities

The frontend handles:

- User interaction.
- Workspace navigation.
- Authentication session management.
- Dashboard presentation.
- Claim management interfaces.
- Document upload interfaces.
- Risk and AI result presentation.
- Review workflows.
- Data visualization.
- API communication.

## 11.3 Backend Responsibilities

The backend handles:

- REST API routing.
- Authentication verification.
- Database access.
- User ownership enforcement.
- Risk assessment.
- Document processing.
- Semantic comparison.
- Deep-learning inference.
- Agentic investigation.
- Human review persistence.
- LLM integration.
- Private storage operations.

## 11.4 External Service Responsibilities

| Service | Responsibility |
|---|---|
| Supabase Auth | User authentication and JWT issuance |
| Supabase PostgreSQL | Persistent relational data |
| Supabase Storage | Private document storage |
| Groq | Language-model inference |
| Hugging Face model repository | Source for the configured pretrained sentence-transformer model when downloaded |

---

# 12. Technology Stack

ClaimPilot uses modern JavaScript, Python, AI/ML, and cloud-service technologies.

## 12.1 Frontend

| Technology | Role |
|---|---|
| React 19 | Component-based user interface |
| Vite 8 | Frontend development and production build tooling |
| JavaScript ES Modules | Application logic |
| React Router 7 | Client-side routing |
| Lucide React | Interface icons |
| Recharts 3 | Charts and analytics |
| Supabase JavaScript SDK | Authentication integration |
| CSS | Application styling |

## 12.2 Backend

| Technology | Role |
|---|---|
| Python | Backend implementation |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| Pydantic | Data validation |
| Pydantic Settings | Configuration-related dependency |
| SQLAlchemy | ORM and database interaction |
| psycopg | PostgreSQL connectivity |
| python-dotenv | Environment configuration |
| python-multipart | Multipart file uploads |

## 12.3 Artificial Intelligence and Machine Learning

| Technology | Role |
|---|---|
| PyTorch | Deep-learning inference |
| TorchVision | PyTorch vision ecosystem dependency |
| Transformers | Transformer model ecosystem |
| Sentence Transformers | Semantic embeddings |
| Accelerate | Model execution ecosystem |
| NumPy | Numerical computation |
| pandas | Data processing |
| Groq SDK | LLM API integration |

## 12.4 Document Processing

| Technology | Role |
|---|---|
| PyMuPDF | PDF processing |
| python-docx | Word document processing |
| Pillow | Image processing |
| pytesseract | OCR integration |
| python-dateutil | Date-related utilities |

## 12.5 Database and Cloud Services

| Technology | Role |
|---|---|
| Supabase | Authentication, PostgreSQL, and Storage services |
| PostgreSQL | Relational database |
| SQLAlchemy | Database abstraction |
| JWT | Authenticated API requests |
| JWKS | Public signing-key retrieval and verification |
| Groq API | AI reasoning and conversational capabilities |

## 12.6 Development and Quality Tools

| Tool | Role |
|---|---|
| Git | Version control |
| GitHub | Source-code hosting |
| npm | Frontend package management |
| Vite | Development and build |
| pytest | Python testing |
| HTTPX | HTTP testing client |
| oxlint | JavaScript/TypeScript linting |

---

# 13. Repository Structure

The repository is organized into frontend and backend components.

```text
ClaimPilot/
│
├── backend/
│   │
│   ├── app/
│   │   │
│   │   ├── main.py
│   │   │
│   │   ├── agents/
│   │   │   └── claim_investigation.py
│   │   │
│   │   ├── api/
│   │   │   ├── claims.py
│   │   │   ├── documents.py
│   │   │   ├── ai.py
│   │   │   ├── semantic.py
│   │   │   ├── agentic.py
│   │   │   ├── reviews.py
│   │   │   └── copilot.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   │
│   │   ├── database/
│   │   │   └── connection.py
│   │   │
│   │   ├── intelligence/
│   │   │   ├── ai/
│   │   │   │   └── reviewer.py
│   │   │   │
│   │   │   ├── classification/
│   │   │   │   └── classifier.py
│   │   │   │
│   │   │   ├── deep_learning/
│   │   │   │   ├── inference.py
│   │   │   │   └── preprocessing.py
│   │   │   │
│   │   │   ├── extraction/
│   │   │   │   └── insurance_extractor.py
│   │   │   │
│   │   │   ├── ocr/
│   │   │   │   └── extractor.py
│   │   │   │
│   │   │   ├── risk/
│   │   │   │   └── engine.py
│   │   │   │
│   │   │   └── semantic/
│   │   │       └── engine.py
│   │   │
│   │   ├── models/
│   │   │   ├── claim.py
│   │   │   ├── document.py
│   │   │   ├── human_review.py
│   │   │   ├── ft_transformer.py
│   │   │   └── artifacts/
│   │   │       ├── claimpilot_ft_transformer.pt
│   │   │       └── claimpilot_model_metadata.json
│   │   │
│   │   ├── schemas/
│   │   │
│   │   ├── services/
│   │   │   └── supabase_storage.py
│   │   │
│   │   └── ...
│   │
│   └── requirements.txt
│
├── frontend/
│   │
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── HumanReviewPanel.jsx
│   │   ├── DiscoverClaimPilot.jsx
│   │   │
│   │   └── lib/
│   │       ├── api.js
│   │       └── supabase.js
│   │
│   ├── package.json
│   ├── vite.config.js
│   └── ...
│
├── .env
├── .gitignore
└── README.md
```

The structure above highlights the principal implementation areas. Additional schemas, models, stylesheets, tests, and supporting modules may exist in the repository.

---

# 14. Application Workflow

## 14.1 Authentication Workflow

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Supabase as Supabase Auth
    participant API as FastAPI Backend

    User->>Frontend: Sign in
    Frontend->>Supabase: Authenticate
    Supabase-->>Frontend: Session and access token
    Frontend->>API: API request with Bearer token
    API->>Supabase: Retrieve JWKS signing key
    API->>API: Verify JWT signature and claims
    API-->>Frontend: Authorized response
```

The frontend obtains the authenticated session from Supabase.

The API client attaches the access token to backend requests using the HTTP Authorization header.

The backend verifies the token before granting access to protected endpoints.

## 14.2 Claim Assessment Workflow

```mermaid
flowchart TD
    A["Create or retrieve claim"] --> B["Validate claim information"]
    B --> C["Run deterministic risk assessment"]
    C --> D["Generate risk score and explanations"]
    D --> E["Persist claim information"]
    E --> F["Optional AI analysis"]
    F --> G["Semantic comparison"]
    G --> H["Structured model assessment"]
    H --> I["LLM-assisted review"]
    I --> J["Present investigation results"]
    J --> K["Human verification"]
```

## 14.3 Document Processing Workflow

```mermaid
flowchart TD
    A["Upload document"] --> B["Validate extension and content"]
    B --> C["Check file size and structure"]
    C --> D["Extract text or OCR content"]
    D --> E["Extract insurance information"]
    E --> F["Classify document"]
    F --> G["Evaluate claim relevance"]
    G --> H["Upload to private storage"]
    H --> I["Persist document metadata"]
    I --> J["Human verification"]
```

## 14.4 Human Review Workflow

```mermaid
flowchart TD
    A["Open review queue"] --> B["Select claim"]
    B --> C["Examine claim information"]
    C --> D["Inspect documents and intelligence"]
    D --> E["Complete verification checklist"]
    E --> F["Record notes and evidence references"]
    F --> G{"Review action"}
    G --> H["Request information"]
    G --> I["Return for verification"]
    G --> J["Escalate"]
    G --> K["Recommend approval"]
    G --> L["Recommend rejection"]
    G --> M["Complete review"]
    H --> N["Persist review history"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

---

# 15. Database and Data Management

ClaimPilot uses SQLAlchemy for relational database interaction.

The database connection layer supports SQLite for local development and testing, while authenticated user-scoped production database sessions require PostgreSQL.

## 15.1 Core Data Models

The current backend includes the following principal data models:

- `Claim`
- `Document`
- `HumanReview`

### Claim

Stores claim-related information such as:

- Claim reference.
- Claimant name.
- Insurance type.
- Policy number.
- Incident date.
- Claimed amount.
- Description.
- Motor-specific details.
- Claim status.
- Risk score.
- Risk level.
- Risk reasons.
- User ownership.

### Document

Stores document metadata, including:

- Document identifier.
- Owner identifier.
- Associated claim.
- Original filename.
- Stored filename.
- Storage path.
- MIME type.
- File extension.
- File size.
- SHA-256 hash.
- Processing status.
- Classification category.
- Extraction result.

### HumanReview

Stores reviewer activity, including:

- Claim reference.
- Reviewer identity.
- Assigned reviewer.
- Review status.
- Checklist.
- Notes.
- Evidence references.
- Outcome.
- Decision rationale.
- History.
- Timestamps.

## 15.2 PostgreSQL and Row-Level Security Context

For authenticated PostgreSQL sessions, the database connection layer applies the authenticated role and JWT claims to each transaction.

The implementation uses:

```sql
SET LOCAL ROLE authenticated;
```

It also sets the request JWT claims through PostgreSQL configuration:

```sql
SELECT set_config(
    'request.jwt.claims',
    :claims,
    true
);
```

This allows PostgreSQL authorization policies to evaluate the authenticated user's claims.

The database session reapplies this context after transactions begin.

## 15.3 SQLite Development Mode

The backend retains SQLite support for local development and tests.

The default local database URL is:

```text
sqlite:///./data/claimpilot.db
```

The application initializes the SQLite schema through its lifespan handler.

**Important:** Authenticated RLS database sessions require PostgreSQL. SQLite is not a replacement for the production authenticated PostgreSQL configuration.

---

# 16. Authentication and Security

Security is a foundational part of ClaimPilot's architecture.

## 16.1 Supabase Authentication

The frontend uses:

`@supabase/supabase-js`

The backend verifies Supabase-issued JWTs.

## 16.2 JWT Verification

The backend security module:

1. Requires a Bearer token.
2. Constructs the Supabase JWKS endpoint.
3. Retrieves the signing key.
4. Verifies the token signature.
5. Restricts accepted algorithms to ES256.
6. Validates the issuer.
7. Validates the audience.
8. Requires essential claims.
9. Validates the authenticated role.
10. Extracts the authenticated user identifier.

The expected issuer is:

```text
<SUPABASE_URL>/auth/v1
```

The expected audience is:

```text
authenticated
```

## 16.3 User Ownership

Claim, document, and review operations use the authenticated user's identity when querying user-owned records.

This is intended to prevent one authenticated user from accessing another user's claim information through ordinary API operations.

## 16.4 Document Protection

The document service includes:

- File type restrictions.
- File size checks.
- File content validation.
- DOCX archive safety checks.
- User-scoped object paths.
- Authenticated storage operations.
- Short-lived signed download URLs.
- File hashes for integrity-related identification.

## 16.5 Environment Secrets

The following values must remain private:

- Supabase secret keys.
- Database credentials.
- Groq API keys.
- Deployment credentials.
- Any other private service credentials.

Never commit real `.env` files or production secrets to a public repository.

Only frontend-safe Supabase configuration belongs in frontend build variables.

The Supabase publishable key is not equivalent to a Supabase secret/service-role key. Authorization must still be enforced through the database and backend.

---

# 17. API Reference

The backend is built with FastAPI and organizes its routes by functional domain.

Once running locally, interactive API documentation is available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`

## 17.1 General Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application information and status |
| GET | `/api/health` | Backend and dependency health information |
| GET | `/api/auth/me` | Current authenticated user |
| GET | `/api/dashboard` | User-specific dashboard metrics |

## 17.2 Claims API

Base path: `/api/claims`

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/claims/` | Create a claim |
| GET | `/api/claims/` | List and filter claims |
| GET | `/api/claims/{claim_id}` | Retrieve claim details |
| POST | `/api/claims/{claim_id}/analyze` | Reassess an existing claim |
| PUT | `/api/claims/{claim_id}/motor-details` | Update motor-specific details |

Supported list filters include:

- `insurance_type`
- `status`
- `risk_level`
- `limit`
- `offset`

## 17.3 Document API

Base path: `/api/documents`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/documents/` | List documents |
| POST | `/api/documents/upload` | Upload and process a document |
| GET | `/api/documents/{document_id}` | Retrieve document details |
| GET | `/api/documents/claim/{claim_id}` | List documents associated with a claim |
| GET | `/api/documents/download/{document_id}` | Generate a private download URL |

## 17.4 AI API

Base path: `/api/ai`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/ai/status` | Inspect AI component availability |
| POST | `/api/ai/claims/{claim_id}/review` | Generate an AI-assisted claim review |
| POST | `/api/ai/claims/{claim_id}/model-assessment` | Run structured model assessment |

## 17.5 Semantic Intelligence API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/semantic/claims/{claim_id}/similarity` | Find semantically similar claims |

Optional parameter:

`top_k`

Default: `5`

Allowed range: `1–20`

## 17.6 Agentic Investigation API

Base path: `/api/agentic`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/agentic/status` | Inspect agentic system status |
| POST | `/api/agentic/claims/{claim_id}/investigate` | Run motor-claim investigation |

## 17.7 Human Review API

Base path: `/api/reviews`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/reviews/queue` | Retrieve the review queue |
| GET | `/api/reviews/claims/{claim_id}` | Retrieve a claim's review |
| PUT | `/api/reviews/claims/{claim_id}` | Save or update a human review |

## 17.8 Copilot API

Base path: `/api/copilot`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/copilot/status` | Inspect Copilot configuration |
| POST | `/api/copilot/chat` | Submit a conversational request |

Protected endpoints require a valid authenticated Bearer token.

For exact request schemas and response structures, use the generated OpenAPI documentation.

---

# 18. Installation and Local Setup

## 18.1 Prerequisites

Install the following:

- Git.
- Python.
- Node.js.
- npm.
- A Supabase project.
- A Groq API key for LLM-powered functionality.
- A compatible Tesseract OCR installation if OCR functionality requires the local executable.

For deep-learning functionality, install a compatible PyTorch environment.

## 18.2 Clone the Repository

```bash
git clone https://github.com/Ayushcodes-hub/ClaimPilot.git
```

Navigate into the project:

```bash
cd ClaimPilot
```

## 18.3 Backend Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Install backend dependencies from the repository root:

```bash
pip install -r backend/requirements.txt
```

The backend imports use the `backend.app` package path. Run the application from the repository root rather than changing the working directory to `backend`.

## 18.4 Frontend Setup

Open another terminal.

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create the frontend environment file:

```text
frontend/.env.local
```

Add the required frontend variables using the configuration section below.

---

# 19. Environment Configuration

ClaimPilot uses environment variables to separate configuration from application code.

## 19.1 Backend Environment Variables

Create a `.env` file in the repository root.

Example template:

```dotenv
APP_NAME=ClaimPilot
APP_VERSION=1.0.0
DEBUG=false

DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE

SUPABASE_URL=https://YOUR_PROJECT.supabase.co
SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
SUPABASE_SECRET_KEY=YOUR_SUPABASE_SECRET_KEY

GROQ_API_KEY=YOUR_GROQ_API_KEY
GROQ_MODEL=openai/gpt-oss-20b

UPLOAD_DIR=backend/uploads
MAX_UPLOAD_SIZE_MB=15

CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

### Variable Descriptions

| Variable | Description |
|---|---|
| `APP_NAME` | Application name |
| `APP_VERSION` | Application version |
| `DEBUG` | Enables or disables FastAPI debug mode |
| `DATABASE_URL` | SQLAlchemy database connection URL |
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_PUBLISHABLE_KEY` | Supabase publishable key |
| `SUPABASE_SECRET_KEY` | Private Supabase secret configuration |
| `GROQ_API_KEY` | Groq API credential |
| `GROQ_MODEL` | Configured Groq model |
| `UPLOAD_DIR` | Temporary/local upload processing directory |
| `MAX_UPLOAD_SIZE_MB` | Maximum allowed upload size |
| `CORS_ORIGINS` | Comma-separated permitted frontend origins |

Use the correct PostgreSQL connection URL supplied by your database provider.

Production PostgreSQL authentication and RLS configuration must be compatible with ClaimPilot's authenticated database-session implementation.

## 19.2 Frontend Environment Variables

Create:

```text
frontend/.env.local
```

Add:

```dotenv
VITE_API_URL=http://127.0.0.1:8000

VITE_SUPABASE_URL=https://YOUR_PROJECT.supabase.co

VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
```

### Frontend Variable Descriptions

| Variable | Description |
|---|---|
| `VITE_API_URL` | Backend API base URL |
| `VITE_SUPABASE_URL` | Supabase project URL |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Frontend-safe Supabase publishable key |

**Security warning:** Vite exposes variables prefixed with `VITE_` to browser-side application code. Never place database passwords, Supabase secret keys, Groq credentials, or private server credentials in these variables.

## 19.3 Production CORS

For deployment, configure:

```dotenv
CORS_ORIGINS=https://YOUR-FRONTEND-DOMAIN
```

Use the actual frontend origin.

The backend reads `CORS_ORIGINS`; setting an unrelated variable such as `ALLOWED_ORIGINS` does not configure its CORS middleware.

---

# 20. Running the Application

## 20.1 Start the Backend

From the repository root:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend should be accessible at:

```text
http://127.0.0.1:8000
```

Health endpoint:

```text
http://127.0.0.1:8000/api/health
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## 20.2 Start the Frontend

From the `frontend` directory:

```bash
npm run dev
```

The Vite development server normally runs at:

```text
http://localhost:5173
```

## 20.3 Build the Frontend

```bash
npm run build
```

## 20.4 Preview the Production Build

```bash
npm run preview
```

## 20.5 Run Frontend Linting

```bash
npm run lint
```

---

# 21. Model Artifacts

The FT-Transformer inference pipeline expects two artifacts.

```text
backend/app/models/artifacts/
├── claimpilot_ft_transformer.pt
└── claimpilot_model_metadata.json
```

## 21.1 Model Checkpoint

`claimpilot_ft_transformer.pt`

Contains the trained PyTorch model state dictionary.

## 21.2 Model Metadata

`claimpilot_model_metadata.json`

Contains model-related metadata required for inference, including:

- Model scope.
- Model configuration.
- Numerical columns.
- Categorical feature information.
- Category cardinalities.
- Decision threshold.
- Evaluation metrics, where available.

## 21.3 Model Loading

The inference pipeline:

- Checks for both artifacts.
- Loads and validates metadata.
- Reconstructs the FT-Transformer architecture.
- Loads the checkpoint with CPU mapping.
- Uses strict state-dictionary loading.
- Sets the model to evaluation mode.
- Caches the model after successful loading.

A deployment missing these artifacts cannot perform the trained structured-model inference successfully.

The semantic model is configured separately and may be downloaded when the embedding engine is first initialized. This can increase initial startup or first-request time.

---

# 22. Deployment Architecture

ClaimPilot is designed with independently deployable frontend and backend components.

## 22.1 Frontend Deployment

The React application can be built using Vite and hosted on a static frontend hosting platform.

The frontend deployment requires:

```text
Root directory: frontend
Build command: npm install && npm run build
Output directory: dist
```

Configure the frontend environment variables in the hosting provider:

```dotenv
VITE_API_URL=https://YOUR-BACKEND-DOMAIN
VITE_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
```

## 22.2 Backend Deployment

The FastAPI application can be deployed as a Python web service.

From the repository root, the general commands are:

**Build command:**

```bash
pip install -r backend/requirements.txt
```

**Start command:**

```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT
```

Keep the repository root as the backend working directory because the application imports modules using the `backend.app` package path.

The backend deployment must include the required model artifacts and a compatible Python/PyTorch environment.

## 22.3 Render Deployment Considerations

Render can host the FastAPI service.

However, the complete ML dependency stack requires more memory and CPU resources than a minimal API service.

In particular:

- PyTorch increases installation and runtime requirements.
- Sentence Transformers loads pretrained embedding models.
- Document processing may require additional native system dependencies.
- Model loading can consume substantial memory.
- Free instances have limited compute and may spin down when inactive.

A successful application build does not automatically prove that every AI endpoint can run reliably.

The deployment should be validated through health checks, model-status endpoints, document processing, and representative authenticated requests.

## 22.4 Frontend and Backend Integration

The frontend uses:

```dotenv
VITE_API_URL=https://YOUR-BACKEND-DOMAIN
```

The backend must allow the deployed frontend origin through `CORS_ORIGINS`.

Supabase authentication and storage configuration must also be correct for the production environment.

## 22.5 Production Readiness Checklist

- [ ] Frontend deployed successfully.
- [ ] Backend deployed successfully.
- [ ] Backend health endpoint responds.
- [ ] Supabase URL configured.
- [ ] Supabase publishable key configured.
- [ ] Database connection configured.
- [ ] PostgreSQL authenticated-role permissions verified.
- [ ] Row-level security policies reviewed.
- [ ] Groq API key configured.
- [ ] CORS configured for the deployed frontend.
- [ ] Model checkpoint present.
- [ ] Model metadata present.
- [ ] Sentence-transformer model can load.
- [ ] Tesseract is available if required by the OCR path.
- [ ] Private Storage access verified.
- [ ] Signed document downloads verified.
- [ ] Authentication verified with production JWTs.
- [ ] Resource usage and cold starts evaluated.

---

# 23. Testing and Quality Assurance

ClaimPilot includes Python testing dependencies and an HTTP testing client.

## 23.1 Backend Testing

The project includes:

- `pytest`
- `httpx`

Run the backend test suite from the repository root:

```bash
pytest
```

## 23.2 Frontend Quality Checks

Run:

```bash
npm run lint
```

Build the frontend:

```bash
npm run build
```

## 23.3 API Validation

Use FastAPI's generated Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Test:

- Authentication behavior.
- Claim creation and retrieval.
- Claim ownership enforcement.
- Risk assessment.
- Document upload validation.
- Document processing.
- Private download URL generation.
- Semantic similarity.
- Model availability.
- AI review.
- Agentic investigation.
- Human review actions.
- Dashboard calculations.

## 23.4 Security Testing

Important scenarios include:

- Missing authentication token.
- Invalid JWT.
- Expired JWT.
- Wrong JWT issuer.
- Incorrect audience.
- Unauthorized claim access.
- Unauthorized document access.
- Unauthorized review access.
- Invalid file extension.
- Invalid file signature.
- Oversized document.
- Malformed DOCX archive.
- Missing external service configuration.

A deployment should be tested using separate authenticated accounts to verify that user-owned records remain isolated.

---

# 24. Responsible AI and Explainability

ClaimPilot is designed to support responsible AI-assisted insurance investigation.

## 24.1 Distinguishing Scores

The platform uses several different kinds of outputs.

| Output | Meaning |
|---|---|
| Rule-based risk score | Deterministic investigation-priority indicator |
| Semantic similarity score | Textual similarity between claims |
| Document routing score | Classification-related routing signal |
| FT-Transformer model score | Uncalibrated structured-model output |
| LLM-generated analysis | Language-model reasoning based on supplied context |

These values must not be treated as interchangeable.

## 24.2 Human Verification

The platform explicitly preserves human-review requirements.

Examples include:

- Document extraction requires verification.
- Classification does not establish authenticity.
- Similarity does not establish fraud.
- Model output is not a final decision.
- AI-generated review is not a binding determination.

## 24.3 Transparency

Where possible, ClaimPilot exposes:

- Supporting risk reasons.
- Classification evidence.
- Similarity matches.
- Model scope.
- Model availability.
- Component errors.
- Investigation context.
- Human-review requirements.

## 24.4 Decision Authority

The final insurance decision remains the responsibility of authorized human professionals and applicable organizational procedures.

ClaimPilot is an investigative assistance platform, not an autonomous insurance adjudication authority.

---

# 25. Performance and Scalability Considerations

The system combines lightweight API operations with computationally demanding AI services.

These workloads should be considered separately.

## 25.1 Lightweight Operations

Examples:

- Health checks.
- Authentication verification.
- Claim retrieval.
- Dashboard queries.
- Review record retrieval.

These are conventional API and database operations.

## 25.2 Computationally Intensive Operations

Examples:

- Sentence
