# ClaimPilot
### Agentic AI & Deep Learning-Powered Motor Insurance Claims Intelligence Platform

<p align="center">
  <strong>From Claim Data to Intelligent Investigation.</strong>
</p>

<p align="center">
  <a href="https://claimpilot-xi.vercel.app/"><strong>🌐 LIVE APPLICATION</strong></a>
  &nbsp; • &nbsp;
  <a href="https://github.com/Ayushcodes-hub/ClaimPilot"><strong>💻 GITHUB REPOSITORY</strong></a>
</p>

---

## 1. Introduction

**ClaimPilot** is an Agentic AI-powered motor insurance claims intelligence and investigation platform that combines autonomous AI workflows, Deep Learning, Generative AI, Natural Language Processing, Transformer architectures, semantic intelligence, and intelligent document processing.

Motor insurance claim investigation is a complex, information-intensive process. Investigators must examine claim records, accident descriptions, policy information, financial details, supporting documents, and other available evidence before developing an understanding of a case.

Traditional workflows can involve repetitive document reviews, manual information extraction, cross-referencing records, identifying inconsistencies, and preparing investigation summaries.

ClaimPilot introduces an intelligent, agent-oriented approach to this process.

Rather than functioning as a conventional chatbot that simply responds to questions, ClaimPilot is designed around an **Agentic AI architecture** in which intelligent components can interpret user objectives, work with available claim context, coordinate investigation tasks, invoke specialized analytical capabilities, and generate contextual results.

The platform brings together multiple complementary technologies:

- **Agentic AI:** Goal-oriented, multi-step AI-assisted investigation workflows.
- **Deep Learning:** Transformer-based neural architectures for structured claim analysis.
- **Generative AI:** Contextual reasoning, explanations, and conversational assistance.
- **Natural Language Processing:** Understanding and processing insurance-related text.
- **Semantic Intelligence:** Meaning-based comparison using sentence embeddings.
- **Document Intelligence:** Information extraction from PDFs, Word documents, and images.
- **Risk Assessment:** Configurable rule-based evaluation and analytical indicators.
- **Human-in-the-loop investigation:** Investigator oversight and decision authority.

The objective is to transform fragmented insurance claim information into structured, contextual, and actionable investigation intelligence.

**ClaimPilot is designed as a decision-support platform.** Its AI agents, Deep Learning outputs, and risk indicators assist investigators; they do not independently establish fraud or make final claim approval or rejection decisions.

---

## 2. Live Application

<p align="center">
  <a href="https://claimpilot-xi.vercel.app/">
    <strong>https://claimpilot-xi.vercel.app/</strong>
  </a>
</p>

---

## 3. The Core Idea: Agentic AI for Insurance Investigation

The defining feature of ClaimPilot is its Agentic AI approach.

A conventional conversational assistant generally follows a question-and-answer interaction pattern. An agentic system goes further: it can interpret an objective, identify relevant information, select appropriate capabilities, perform a sequence of tasks, and synthesize the results.

ClaimPilot is designed to apply this paradigm to motor insurance investigation.

### What makes ClaimPilot agentic?

Its agent-oriented approach focuses on five fundamental capabilities.

**1. Goal Interpretation**

The system interprets the authenticated user's request and determines the relevant claim-related context and information required to address it.

**2. Contextual Information Access**

The AI assistant works with available claim records, relevant statuses, risk indicators, and supporting information rather than relying solely on generic knowledge.

**3. Tool-Oriented Execution**

An agentic investigation workflow can coordinate specialized operations such as document processing, claim information retrieval, semantic comparison, and analytical evaluation.

**4. Multi-Step Reasoning**

Investigation questions may require multiple stages of analysis. The system is designed to organize relevant findings and synthesize them into a coherent response.

**5. Contextual Response Generation**

The final output is intended to communicate findings in a clear, structured, and understandable format, helping investigators determine what deserves further attention.

### Agentic AI versus conventional chatbot interaction

| Conventional chatbot | ClaimPilot's agentic approach |
|---|---|
| Primarily question and answer | Goal-oriented investigation assistance |
| Responds to direct prompts | Organizes multi-step tasks |
| Primarily conversational | Conversational and tool-oriented |
| Limited to supplied conversational context | Designed to use relevant claim context |
| Produces general responses | Produces claim-focused insights |
| Primarily text generation | Coordinates specialized intelligence capabilities |

The key distinction is that ClaimPilot treats AI as an investigation assistant capable of coordinating analytical operations, rather than merely a text-generation interface.

---

## 4. Core Features

### 4.1 Agentic AI Investigation Assistant

The ClaimPilot Copilot serves as the conversational intelligence layer of the platform.

It is designed to help authenticated users interact with claim information through natural language while supporting structured investigation workflows.

**Key capabilities:**

- Interpret investigation-related objectives.
- Understand claim-specific questions.
- Retrieve and use relevant available claim context.
- Coordinate specialized analytical tasks.
- Assist with document-related investigation.
- Explain claim statuses and risk indicators.
- Synthesize findings into readable responses.
- Provide contextual claim portfolio explanations.

The agentic approach emphasizes task orchestration, contextual information, and tool-oriented assistance.

### 4.2 Generative AI and Contextual Reasoning

ClaimPilot integrates Large Language Model capabilities through the Groq API.

The language-model layer supports natural-language understanding and response generation.

Its intended applications include:

- Conversational claim assistance.
- Investigation summaries.
- Contextual explanations.
- Natural-language interpretation of structured information.
- Document-related assistance.
- Multi-step analytical response synthesis.

The LLM acts as a reasoning and language-generation component within the broader platform architecture. It is complemented by structured data, application logic, and specialized analytical components.

### 4.3 Deep Learning-Based Structured Claim Analysis

ClaimPilot incorporates the **FT-Transformer architecture** for structured or tabular claim analysis.

FT-Transformer is a Transformer-based neural architecture designed for tabular data.

Unlike conventional sequence-based language processing, tabular Transformers learn representations of structured features and use attention mechanisms to model relationships between them.

In a motor insurance context, structured information can include claim attributes, financial information, policy-related fields, and other available variables.

**Why FT-Transformer?**

- Transformer-based feature representation.
- Attention-based modeling of relationships between structured attributes.
- Ability to capture interactions among tabular features.
- A neural approach to structured insurance data analysis.
- A complementary analytical component within an agentic investigation workflow.

The model's outputs can support claim analysis and investigation prioritization, subject to appropriate training, validation, and calibration.

### 4.4 Semantic Intelligence and NLP

ClaimPilot integrates Sentence Transformers to understand relationships between textual information.

The `all-MiniLM-L6-v2` model produces dense vector embeddings that represent semantic information.

These embeddings enable comparison based on meaning rather than requiring exact keyword matches.

**Applications:**

- Comparing accident descriptions.
- Identifying semantically related statements.
- Finding related textual information.
- Supporting document comparisons.
- Detecting potentially relevant similarities between claim narratives.

Semantic similarity is a supporting investigation signal. Similarity alone does not establish duplicate claims, fraud, or intentional misconduct.

### 4.5 Intelligent Document Processing

Insurance investigations involve information distributed across different file formats.

ClaimPilot incorporates document-processing capabilities to support the conversion of unstructured information into usable digital content.

Supported technologies include:

- **PyMuPDF:** PDF text extraction and document processing.
- **python-docx:** Microsoft Word document processing.
- **Pillow:** Image manipulation and preprocessing.
- **pytesseract:** Optical Character Recognition.

The document intelligence workflow can support:

1. Document ingestion.
2. Format-specific processing.
3. Text extraction.
4. OCR for image-based information.
5. Text preparation.
6. Downstream semantic and AI-assisted analysis.

This creates a bridge between unstructured insurance documents and intelligent investigation workflows.

### 4.6 Rule-Based Risk Intelligence

ClaimPilot incorporates a configurable rule-based risk evaluation approach.

This component evaluates available claim attributes and configured conditions to highlight indicators that may deserve additional investigation.

Possible areas of evaluation include:

- Claim characteristics.
- Financial indicators.
- Policy-related information.
- Document inconsistencies.
- Relevant claim attributes.
- Other configured investigation conditions.

Rule-based evaluation provides a complementary and interpretable analytical layer alongside Deep Learning and Generative AI.

Risk indicators are not equivalent to calibrated fraud probabilities.

### 4.7 Claim Portfolio Intelligence

The platform provides a centralized environment for understanding available claim information.

Dashboard-oriented functionality includes:

- Claim portfolio visibility.
- Claim status monitoring.
- Risk indicator presentation.
- Investigation-related information.
- Analytical visualizations.
- Access to relevant platform modules.

### 4.8 Secure Authentication and Data Management

ClaimPilot integrates Supabase services for authentication, database management, and document storage.

The platform uses:

- Supabase Auth for identity management.
- PostgreSQL for relational data persistence.
- Supabase Storage for file management.
- Row Level Security for database access control.

These services provide the data foundation for the application.

---

## 5. Technology Stack

ClaimPilot brings together modern frontend engineering, backend development, Agentic AI, Deep Learning, NLP, and cloud infrastructure.

### Frontend Engineering

| Technology | Role |
|---|---|
| React 19 | Component-based user interface |
| Vite 8 | Development server and production build tooling |
| JavaScript | Application logic |
| React Router 7 | Client-side navigation |
| Recharts 3 | Interactive data visualization |
| Lucide React | Icon system |
| CSS | UI styling and presentation |
| Supabase JavaScript SDK | Frontend Supabase integration |

### Backend Engineering

| Technology | Role |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API development |
| Uvicorn | ASGI server |
| Pydantic | Request validation and data serialization |
| SQLAlchemy | Database interaction and ORM |
| NumPy | Numerical computation |
| Pandas | Structured data preparation and processing |

### Agentic AI and Generative AI

| Technology | Role |
|---|---|
| Groq API | Large Language Model inference |
| Large Language Models | Language understanding and generation |
| Agentic AI architecture | Goal-oriented task coordination |
| Tool-oriented workflows | Access to specialized application capabilities |
| Context-aware prompting | Claim-specific conversational assistance |
| Natural Language Processing | Understanding insurance-related text |

### Deep Learning and Transformer Technologies

| Technology | Role |
|---|---|
| FT-Transformer | Transformer-based structured data analysis |
| Sentence Transformers | Semantic representation of text |
| all-MiniLM-L6-v2 | Dense sentence embeddings |
| Attention mechanisms | Modeling relationships between input features |
| Vector representations | Semantic comparison and similarity analysis |
| PyTorch | Deep Learning framework, where used by the model implementation |

### Document Intelligence

| Technology | Role |
|---|---|
| PyMuPDF | PDF processing |
| python-docx | Word document processing |
| Pillow | Image processing |
| pytesseract | OCR |
| NumPy | Numerical processing |
| Pandas | Data preparation |

### Database and Infrastructure

| Technology | Role |
|---|---|
| Supabase | Managed backend platform |
| PostgreSQL | Relational database |
| Supabase Auth | Authentication |
| Supabase Storage | File storage |
| Row Level Security | Data access policies |
| Vercel | Frontend deployment |
| Git | Version control |
| GitHub | Repository hosting and collaboration |

---

## 6. System Architecture

ClaimPilot follows a modular architecture that separates the presentation layer, application services, intelligence components, and persistent data services.

```mermaid
flowchart TB
    U[Authenticated User]

    U --> FE[React 19 Frontend]

    FE --> AUTH[Supabase Authentication]
    FE --> API[FastAPI Backend]

    API --> AGENT[Agentic AI Orchestration]

    AGENT --> CONTEXT[Claim Context and Information Retrieval]
    AGENT --> TOOLS[Specialized Tool Execution]
    AGENT --> REASON[Multi-Step Task Coordination]
    AGENT --> RESPONSE[Contextual Response Generation]

    TOOLS --> DOC[Document Intelligence]
    TOOLS --> NLP[Semantic NLP]
    TOOLS --> DL[Deep Learning Analysis]
    TOOLS --> RISK[Rule-Based Risk Evaluation]

    DOC --> OCR[PDF DOCX and OCR Processing]
    NLP --> EMB[Sentence Transformers]
    DL --> FT[FT-Transformer]
    RESPONSE --> LLM[Groq API and LLM]

    API --> DATA[Supabase Services]

    DATA --> DB[PostgreSQL]
    DATA --> STORAGE[Supabase Storage]
    DATA --> SECURITY[Access Policies]

    FE --> DASH[Interactive Dashboard]
```

### Architectural Layers

**1. Presentation Layer**

React provides the application interface, dashboards, charts, navigation, and conversational user experience.

**2. Authentication Layer**

Supabase Auth manages user authentication and identity-related operations.

**3. Application Layer**

FastAPI provides backend services, API endpoints, validation, and coordination between application components.

**4. Agentic Intelligence Layer**

This is the central orchestration layer. It is designed to interpret objectives, coordinate relevant tasks, access contextual information, and invoke specialized capabilities.

**5. Deep Learning and Analytical Layer**

Specialized components perform structured data analysis, semantic comparison, document processing, and configurable risk evaluation.

**6. Generative AI Layer**

The LLM provides natural-language understanding, contextual reasoning, and response generation.

**7. Data Layer**

Supabase provides PostgreSQL database services, authentication integration, and file storage.

---

## 7. Agentic Investigation Workflow

A central design principle of ClaimPilot is the transformation of an investigation objective into a sequence of coordinated operations.

```mermaid
flowchart TD
    A[User Investigation Request]
    B[Agent Interprets Objective]
    C[Identify Required Claim Context]
    D[Retrieve Available Information]
    E{Which Analysis Is Relevant?}

    F[Document Processing]
    G[Semantic Comparison]
    H[Deep Learning Analysis]
    I[Rule-Based Risk Evaluation]

    J[Collect Analytical Findings]
    K[LLM-Assisted Synthesis]
    L[Structured Investigation Response]
    M[Human Investigator Review]

    A --> B --> C --> D --> E
    E --> F
    E --> G
    E --> H
    E --> I

    F --> J
    G --> J
    H --> J
    I --> J

    J --> K --> L --> M
```

This illustrates the intended agentic workflow and the relationship between specialized analytical components. The actual execution path depends on the user's request, available information, and configured application capabilities.

### Why Agentic AI Matters

Insurance investigation is rarely a single-operation problem.

A question about a claim may require retrieving claim context, reviewing documents, comparing descriptions, examining risk indicators, and synthesizing the results.

An agentic approach provides an architectural foundation for coordinating these different operations through a unified interface.

It also allows specialized components to remain modular rather than forcing every analytical operation into one general-purpose language model.

---

## 8. Deep Learning and NLP Methodology

### 8.1 FT-Transformer

FT-Transformer applies Transformer-based learning to tabular data.

At a high level, structured input features are transformed into representations that can be processed using attention mechanisms.

The architecture allows relationships between different features to contribute to the learned representation.

Conceptually:

```text
Structured Claim Features
          |
          v
Feature Tokenization
          |
          v
Transformer Encoder
          |
          v
Attention-Based Feature Interaction
          |
          v
Prediction / Analytical Output
```

The architecture is relevant when structured insurance attributes contain meaningful relationships that are difficult to capture through isolated feature evaluation.

### 8.2 Sentence Transformers

Sentence Transformers convert textual information into dense vector representations.

For sentence embeddings \(A\) and \(B\), cosine similarity is:

\[
\operatorname{Similarity}(A,B)=
\frac{A\cdot B}{\|A\|\|B\|}
\]

The resulting score provides a measure of semantic similarity between the represented texts.

This can help identify related accident descriptions even when their wording is different.

### 8.3 Generative AI

The Groq API provides access to language-model inference.

The language model can be used to interpret questions, explain available information, and generate natural-language responses.

Its role is complementary to the analytical components:

- Deep Learning processes structured features.
- Sentence Transformers represent textual meaning.
- Document processing extracts information.
- Rule-based evaluation identifies configured conditions.
- The LLM communicates contextual findings.

---

## 9. Data and Intelligence Flow

ClaimPilot is designed to work with both structured and unstructured information.

| Information Type | Processing Approach |
|---|---|
| Claim attributes | Structured data processing |
| Policy information | Contextual claim information |
| Accident descriptions | NLP and semantic embeddings |
| PDF documents | PyMuPDF |
| Word documents | python-docx |
| Scanned documents | OCR |
| Structured claim features | FT-Transformer |
| Configured risk conditions | Rule-based evaluation |
| Natural-language queries | LLM-assisted interpretation |

The combination of these approaches allows different information types to contribute to a broader investigation context.

---

## 10. Backend API and Application Design

FastAPI provides the backend application framework.

Its primary responsibilities include:

- Exposing application API endpoints.
- Validating incoming requests.
- Coordinating application services.
- Connecting frontend operations with backend functionality.
- Integrating intelligence components.
- Handling structured application data.

Pydantic provides request and response validation, while SQLAlchemy supports relational database interactions.

Uvicorn serves the FastAPI application through the ASGI interface.

This modular backend design supports the separation of application logic from specialized AI and document-processing components.

---

## 11. Database and Security Architecture

ClaimPilot uses Supabase as its managed data platform.

### PostgreSQL

PostgreSQL provides relational data persistence for structured application information.

### Supabase Authentication

Supabase Auth supports user identity management and authenticated access.

### Supabase Storage

Storage provides a service for managing uploaded files and supporting document-related workflows.

### Row Level Security

PostgreSQL Row Level Security can enforce access restrictions at the database level.

Security considerations include:

- Keeping secret API keys on the server.
- Using publishable credentials only in appropriate frontend contexts.
- Applying least-privilege access policies.
- Validating user authorization on backend operations.
- Protecting sensitive insurance documents.
- Avoiding unnecessary exposure of personal information.
- Restricting database access through appropriate policies.

---

## 12. Development and Installation

### Prerequisites

- Git
- Node.js
- npm
- Python
- pip
- Supabase project credentials
- Groq API credentials

### Step 1: Clone the Repository

```bash
git clone https://github.com/Ayushcodes-hub/ClaimPilot.git
cd ClaimPilot
```

### Step 2: Frontend Installation

```bash
cd frontend
npm install
```

Create a `.env.local` file inside the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=YOUR_SUPABASE_PROJECT_URL
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
```

Start the development server:

```bash
npm run dev
```

Build the frontend:

```bash
npm run build
```

### Step 3: Backend Environment

Return to the repository root:

```bash
cd ..
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r backend/requirements.txt
```

Run the application from the repository root using:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

The development frontend and backend can then communicate through the configured API URL.

---

## 13. Environment Configuration

The application uses environment variables for service configuration.

### Frontend

| Variable | Description |
|---|---|
| `VITE_API_URL` | Backend API base URL |
| `VITE_SUPABASE_URL` | Supabase project URL |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Supabase publishable key |

### Backend

The backend may require configuration for:

- Groq API credentials.
- Supabase service configuration.
- Database connectivity.
- Document processing.
- Other application-specific services.

**Security note:** Never commit `.env` files, private API keys, database passwords, or service-role credentials to GitHub.

---

## 14. Engineering Principles

ClaimPilot is built around several important engineering principles.

### Modularity

The application separates frontend presentation, backend services, AI components, and data management.

### Specialized Intelligence

Different technologies are assigned different responsibilities instead of relying on one model for every task.

### Agent-Oriented Design

The Agentic AI architecture provides a framework for coordinating multi-step investigation operations.

### Explainability

Investigation outputs should communicate the relevant information and supporting indicators rather than presenting unsupported conclusions.

### Human Oversight

AI-generated insights assist investigators while preserving human authority over insurance decisions.

### Secure Data Handling

Authentication, authorization, storage, and database policies are important parts of the platform's design.

---

## 15. Limitations and Responsible AI

Insurance is a high-impact domain. ClaimPilot therefore distinguishes analytical assistance from authoritative decisions.

- Semantic similarity is not proof of fraud.
- Rule-based risk indicators are not calibrated fraud probabilities.
- Deep Learning outputs depend on training data and model validation.
- LLM-generated explanations can contain errors and require verification.
- OCR and document extraction may produce incomplete or inaccurate text.
- Agentic workflows must operate within appropriate permissions and data-access restrictions.
- Final claim decisions must remain with authorized human professionals.

Responsible AI, privacy, transparency, and investigator oversight are essential to trustworthy insurance intelligence.

---

## 16. Future Scope

Potential directions for further development include:

- Specialized insurance investigation agents.
- More advanced multi-agent coordination.
- Retrieval-Augmented Generation (RAG) for grounded claim assistance.
- Knowledge graphs for relationships among claims, policies, vehicles, and documents.
- Multimodal document intelligence.
- Improved accident-image understanding.
- Advanced document inconsistency analysis.
- Explainable Deep Learning.
- Model evaluation and calibration.
- Investigation audit trails.
- Advanced claim portfolio analytics.
- Human feedback-driven investigation workflows.

These are development directions, not claims that every capability is already implemented.

---

## 17. Project Impact

ClaimPilot explores how Agentic AI and Deep Learning can be applied to a practical insurance investigation problem.

By bringing together conversational intelligence, document processing, semantic understanding, structured data analysis, and rule-based evaluation, the platform demonstrates how multiple AI techniques can work together within a domain-specific software system.

Its broader goal is to reduce fragmented investigation workflows and make relevant claim information easier to understand, review, and act upon.

The project represents an application of modern AI engineering to the intersection of:

- Insurance technology (InsurTech).
- Agentic AI.
- Deep Learning.
- Generative AI.
- Natural Language Processing.
- Document Intelligence.
- Intelligent Workflow Automation.

---

## 18. Author and Project

**ClaimPilot — Agentic AI & Deep Learning-Powered Motor Insurance Claims Intelligence**

GitHub: https://github.com/Ayushcodes-hub/ClaimPilot

Live Application: https://claimpilot-xi.vercel.app/

---

<p align="center">
  <strong>ClaimPilot</strong>
  <br/>
  Intelligent Investigation. Human-Guided Decisions.
  <br/>
  Built with Agentic AI, Deep Learning, and Generative AI.
</p>
