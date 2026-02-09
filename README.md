**AI-Assisted Application Configuration Tool**

This project is a local, AI-assisted configuration management system that allows application configuration values to be updated using natural language commands.

Instead of manually editing JSON files, users can send plain-English requests such as:
- set tournament service memory to 1024mb
- set GAME_NAME env to toyblast for matchmaking service
- lower cpu limit of chat service to %80

The system understands the request, validates it using JSON Schema, updates the configuration values, and returns the modified result.

The main goal of this project is to demonstrate how AI can be integrated into a DevOps-style system safely and in a controlled way.

**Project Structure**
The system consists of three independent services:

**Schema Service**
- Serves JSON Schemas for applications
- Defines allowed fields and constraints

**Values Service**
- Serves and stores current configuration values
- Values are validated against schemas before being updated

**Bot Service**
- Accepts natural language input
- Uses a local AI model (Ollama) to generate configuration updates
- Coordinates the full request flow

Schemas and values are intentionally separated to keep validation reliable and the system easy to reason about.


**How to Run**

*Requirements*
- Docker
- Docker Compose
- Ollama installed and running locally
Make sure Ollama is running before starting the system:
ollama serve


*Start the System*
From the project root directory:
docker compose up
All services will start together and automatically restart if any of them stop.


**How to Test**
Once the system is running, you can test it using curl.

*Example 1 – Update tournament memory*
curl -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"set tournament service memory to 1024mb"}'

*Example 2 – Update matchmaking environment variable*
curl -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"set GAME_NAME env to toyblast for matchmaking service"}'

*Example 3 – Update chat CPU limit*
curl -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"lower cpu limit of chat service to %80"}'
Each request returns the updated configuration as JSON.


**Ports and Services** 

*Service*         *Port*
Schema Service	   5001
Values Service	   5002
Bot Service	       5003

**Notes**
- All services are implemented in Python
- The AI model runs locally using Ollama
- No cloud-based AI services are used
- AI output is validated against JSON Schema before being saved