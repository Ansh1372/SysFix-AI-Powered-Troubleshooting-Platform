# 🚀 SysFix: AI-Powered Troubleshooting Platform

SysFix is an autonomous, agentic CLI tool that acts as a DevOps engineer. Instead of a standard chatbot, it is a **State Machine** that takes a vague problem statement, creates a troubleshooting plan, safely executes terminal commands to gather evidence, analyzes the output, and generates a root cause report.

## 🏗️ Architecture & Workflow Diagram

SysFix is built using **LangGraph** to construct a directed cyclic graph (state machine) where each node represents an AI Agent with a specific role.

```mermaid
graph TD
    A[User Input: Problem Statement] --> B[Classifier Node]
    
    subgraph LangGraph State Machine
        B -->|Category & Confidence| C[Planner Node]
        C -->|Investigation Steps| D[Safety Gate]
        
        subgraph Execution Engine
            D -->|BLOCKED| H[Skip Step]
            D -->|APPROVAL_REQUIRED| I[Wait for User]
            D -->|SAFE| E[Executor Node]
        end
        
        E -->|Stdout/Stderr/Exit Codes| F[Analyzer Node]
    end
    
    F -->|Root Cause & Suggested Fix| G[Reporter Node]
    G --> J[(SQLite Incident DB)]
    G --> K[Markdown Report]
```

## 🧠 The Agentic Nodes (How it works)
1. **Classifier Agent:** Reads the user's problem and routes it to the correct domain module (`LINUX`, `GIT`, `DOCKER`, or `SPRING`). It assigns an initial confidence score.
2. **Planner Agent:** Creates a 3-7 step plan. For example, if a disk is full, it plans to run `df -h`, `du -sh /*`, etc.
3. **Safety Gate & Executor:** **(Crucial Feature)** Before running any command, the Safety Gate intercepts it. `rm -rf /` is hard-blocked. `systemctl restart` requires human approval. `df -h` is auto-executed. It then wraps Linux/Docker commands in WSL (`wsl bash -c`) to run natively on Windows.
4. **Analyzer Agent:** The "Brain". It reads the raw stdout/stderr from the executed commands. It uses LLM reasoning to determine exactly why a command failed or what the output means, assigning a final confidence score.
5. **Reporter Agent:** Compiles the classification, the raw evidence, and the root cause analysis into a structured Markdown report and saves it to a local SQLite database for historical metrics.

## 💻 Tech Stack & Topics Used

### Core Technology Stack
- **Python 3.11+**: The core language used for the backend logic.
- **LangGraph**: The framework used to orchestrate the multi-agent state machine and manage shared state.
- **Groq API & Llama-3.3-70b-versatile**: The LLM engine providing fast, high-quality reasoning.
- **Typer & Rich**: Used to build the beautiful, colorful Command Line Interface and data tables.
- **SQLite3**: Lightweight local database to store incident history and calculate success metrics.
- **Subprocess & WSL**: Used to execute system-level commands and capture real terminal output.

### Advanced AI/Software Engineering Concepts Demonstrated
- **Agentic Workflows:** Moving away from conversational RAG to autonomous, tool-using agents.
- **State-based Graph Architecture:** Using typed dictionaries (`SysFixState`) to pass data reliably between independent nodes.
- **Module Registry Pattern:** Decoupling the domain logic (Git, Docker, Linux) from the core engine so new modules (like Kubernetes or AWS) can be added without changing the core graph.
- **Safety Engineering:** Hard-coded deterministic rules (Safety Gate) overriding non-deterministic AI outputs to prevent catastrophic system damage.
- **Confidence Thresholding:** The AI drops the incident into `needs_human_review` if its diagnostic confidence drops below 70%, preventing hallucinated fixes.

## 📊 Evaluation Results

*Note: These metrics are based on the initial testing phase against isolated broken scenarios.*

- **Test Cases Executed:** 18
- **Linux:** 4/5 success
- **Git:** 5/5 success
- **Docker:** 4/5 success
- **Spring Boot:** 2/3 success
- **Overall Success Rate:** 83%
- **Average Diagnostic Confidence:** 89%

## ⚠️ Current Limitations

- **Domain Scope:** Supports Linux, Git, Docker, and Spring Boot workflows only.
- **API Dependency:** Requires an active Groq API key (Llama-3 model access).
- **Windows Support:** Limited Windows-native troubleshooting; relies on WSL for executing Linux/Docker diagnostics.
- **Safety Overrides:** Human approval is strictly required for destructive or state-changing actions, limiting fully autonomous remediation.
