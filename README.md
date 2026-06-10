# Real estate voice agent

> A highly sophisticated, automated telephony service engineered for the property sector. This application intercepts incoming communications, orchestrates intelligent dialogues with potential property buyers, and synthesizes structured operational intelligence reports post-interaction.

---

## Technical Index

| Topic | Description |
|---|---|
| [System Synopsis](#system-synopsis) | High-level problem statement and solution overview. |
| [Core Capabilities](#core-capabilities) | Key functional aspects of the application. |
| [System Architecture](#system-architecture) | In-depth architectural data flow and component interaction. |
| [Technology Infrastructure](#technology-infrastructure) | Core libraries, frameworks, and APIs utilized. |
| [Deployment Pipeline](#deployment-pipeline) | Step-by-step local provisioning and execution instructions. |

---

## System Synopsis

Property management firms face an influx of daily inquiries regarding location availability, budget constraints, and structural preferences. Deploying human operators to scale with this demand introduces unsustainable overhead. 

To resolve this operational bottleneck, this system introduces an intelligent conversational interface bound to a physical telephony endpoint. The application operates in a dual capacity:
*   **Intelligent Call Routing & Engagement**: It captures inbound telephony signals, accurately deduces caller intent, dynamically profiles the user, and presents relevant property portfolios.
*   **Automated Intelligence Extraction**: Following termination of the connection, it compiles a rigorous, standardized debriefing document outlining the caller's explicit requirements for immediate downstream CRM consumption.

---

## Core Capabilities

| Capability Category | Technical Description |
|---|---|
| **Synchronous Telephony Processing** | Intercepts physical phone connections and orchestrates audio streams using TwiML and webhooks. |
| **Stateful Interaction Handling** | Maintains rigorous context across multi-turn dialogues utilizing a high-performance LLM backend, ensuring the agent retains short-term memory of budgets, locales, and architectural requests. |
| **Dynamic Heuristic Matching** | Employs predefined persona guidelines to strictly align conversational output with geographical realities (e.g., matching villa requests specifically to Noida or Gurgaon parameters). |
| **Zero-Touch Document Generation** | Instantiates a background process immediately upon call conclusion to synthesize a highly structured text artifact detailing the encounter. |
| **Asynchronous Streaming Optimization** | Architected to deliver sub-second latency on conversational turns by offloading complex processing overhead. |

---

## System Architecture

From an architectural standpoint, the system relies on a decentralized, microservices-oriented event loop that binds external telephony infrastructure to an internal inference engine.

**Data Flow Sequence:**
1.  **Telephony Layer (Ingestion):** An external physical PSTN network routes an inbound connection to our provider. The provider immediately dispatches an HTTP POST webhook containing connection metadata to our exposed edge node.
2.  **API Gateway (Orchestration):** Our edge node acts as a reverse proxy, funneling the payload to the FastAPI application. The application initiates an isolated memory allocation for the session using the unique connection identifier.
3.  **Inference Engine (Processing):** As the caller transmits auditory input, the telephony provider streams transcribed packets to the API gateway. The gateway marshals these packets and forwards them to the LLM (Large Language Model) inference engine.
4.  **Audio Synthesis (Response):** The LLM computes the optimal persona-driven response. The FastAPI application encapsulates this text within a specialized XML markup language and returns it to the telephony provider, which synthesizes it into natural speech for the caller.
5.  **Data Extraction (Post-Processing):** Upon detecting a connection termination event from the telephony provider, the FastAPI application queries the inference engine one final time, instructing it to evaluate the complete session state and dump the extracted telemetry into a localized `.txt` data file.

---

## Technology Infrastructure

| Component | Technology |
|---|---|
| Application Server | Python, FastAPI, Uvicorn |
| Inference Engine | Google Gemini API (`google-generativeai` SDK) |
| Telephony Provider | Twilio Voice API, TwiML |
| Network Tunneling | Ngrok Reverse Proxy |

---

## Deployment Pipeline

Adhere to the following operational procedures to successfully provision the service on a localized environment.

### Environmental Prerequisites

Ensure your system is equipped with the following dependencies before initiating the deployment:
*   A localized Python 3.9+ runtime environment.
*   Administrative access to a telephony provider (e.g., Twilio) with an allocated digital number.
*   A validated API credential from Google AI Studio.
*   A configured and authenticated tunneling daemon (Ngrok).

### Phase 1: Repository Initialization

Clone the source tree and hydrate the Python dependency graph.

```bash
git clone https://github.com/your-org/real-estate-voice-agent.git
cd real-estate-voice-agent
pip install -r requirements.txt
```

### Phase 2: Credential Injection

Locate the primary application router (`src/main.py`) and replace the hardcoded API placeholder with your verified cryptographic key.

```python
genai.configure(api_key="YOUR_ACTUAL_API_KEY_HERE")
```

### Phase 3: Server Execution

Spin up the ASGI web server to bind the application logic to a localized port.

```bash
uvicorn src.main:api_router --reload --port 8000
```
*Note: The application is now bound to `localhost` and listening on port 8000.*

### Phase 4: Network Exposure

Instantiate a secure reverse tunnel in a separate terminal window to expose the local process to external webhook providers.

```bash
ngrok http 8000
```
*Note: Extract the generated HTTPS forwarding URI for the subsequent webhook binding.*

### Phase 5: Webhook Binding

Navigate to your telephony provider's administrative dashboard and map the inbound connection handlers to your newly exposed Ngrok edge.

| Event Trigger | Target URI | Transport Protocol |
|---|---|---|
| Inbound Connection Initiation | `https://<YOUR-NGROK-URI>/incoming-call` | HTTP POST |
| Connection State Modification | `https://<YOUR-NGROK-URI>/call-status` | HTTP POST |

### Phase 6: Operational Verification

Initiate a physical phone call to your assigned telephony number. Engage in dialogue regarding your property specifications. Terminate the connection and verify the immediate generation of a `session_summary_<SESSION_ID>.txt` file within the root project directory.
