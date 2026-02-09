**AI-Assisted Application Configuration Tool**


**1. Project Overview**

In this project, I implemented a local, AI-assisted configuration management system that allows users to update application configuration values using natural language commands.

Instead of manually editing JSON files, the user sends a plain-English request such as:
- “set tournament service memory to 1024mb”
- “lower cpu limit of chat service to %80”

The system understands the request, applies the change safely, validates it using a JSON Schema, and returns the updated configuration.

One of my main goals while working on this project was to learn by doing and understand how AI can be integrated into real DevOps-style systems in a controlled way.


**2. System Architecture**

The system is composed of three separate services, each responsible for a single task:

**Schema Service**
- Serves JSON Schemas for each application
- Schemas define which fields are allowed and what constraints they have
- Schemas are mostly static and do not change often

**Values Service**
- Stores the current configuration values
- Values are validated against the schema before being updated
- Uses the same app_name as the schema service

**Bot Service**
- Accepts natural language input from the user
- Coordinates the whole flow
- Uses a local AI model to apply configuration changes
- Ensures that updates are schema-compliant before saving

Keeping these responsibilities separate helped me reason about the system more clearly and made debugging easier.


**3. Design Decisions**

**3.1 Separating Schema and Values**
I decided to separate schemas and values because:
- Schemas act as a contract and rarely change
- Values change frequently
- Validation should always rely on a stable reference

This approach is similar to how real systems like Kubernetes separate schemas from runtime configurations.

**3.2 Docker Compose Version Field**

While working with Docker Compose, I noticed that newer versions (v2+) no longer require a version field.
Since Docker Compose can automatically infer the correct version and shows warnings when version is present, I decided not to include it in this project.
This keeps the configuration clean and aligned with current Docker best practices.


**4. AI Usage and Reasoning**

**4.1 Why a Local AI Model?**
The project requirements explicitly stated that no cloud-based AI services should be used.

I chose Ollama because:
- It runs completely locally
- No API keys are needed
- It is easy to integrate with Docker
- It works well for structured text generation
The selected model (gemma3:4b) was sufficient for understanding simple configuration-related requests.

**4.2 How AI Is Used**
I intentionally limited what the AI is responsible for.
- The application name is detected deterministically from the user input
- The AI is used only to generate the updated configuration JSON
This decision helped avoid unpredictable behavior and made the system more reliable.


**5. Validation and Safety**
Even though AI generates the updated configuration, the system does not trust the output blindly.

After receiving the AI response:
- The output is cleaned from formatting artifacts
- JSON parsing is attempted
- The result is validated against the JSON Schema
- Invalid configurations are rejected
- Valid configurations are persisted
This ensures that AI-generated changes are always structurally correct.

**6. End-to-End Request Flow**

  1. The user sends a natural language request to the Bot Service
  2. The Bot Service determines the target application
  3. The corresponding schema is fetched from the Schema Service
  4. Current values are fetched from the Values Service
  5. The AI generates an updated values JSON
  6. The output is validated
  7. The updated values are saved and returned

**7. Docker and Runtime Setup**
- All services are containerized using Docker
- Docker Compose is used to run the system
- Services restart automatically if they fail
- Shared data is mounted using volumes

The entire system can be started with:
docker compose up

**8. Challenges Encountered and How I Solved Them**

*Invalid AI JSON Responses*
Problem:
Sometimes the AI returned JSON wrapped inside Markdown code blocks.

Solution:
I improved the prompts and added a cleaning step before parsing the JSON.


*Application Name Detection Issues*
Problem:
The AI occasionally returned unrelated words instead of the application name.

Solution:
I removed AI-based application detection and handled this part deterministically from the user input.


*Docker Compose Warnings*
Problem:
Docker Compose displayed warnings about deprecated fields.

Solution:
I learned that the version field is no longer required and removed it intentionally.


**9. Trade-offs and Assumptions**

*Trade-offs*
- Only one application is updated per request
- Simplicity was preferred over complex orchestration
- AI flexibility was limited for safety

*Assumptions*
- Schemas exist for all applications
- Values files are already present
- User input is reasonably clear

**10. Final Thoughts**
This project helped me understand how AI can be used as a supporting tool rather than a decision-maker.

My main focus was building a system that is:
- Understandable
- Safe
- Aligned with real-world DevOps practices