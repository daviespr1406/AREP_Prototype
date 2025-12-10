# AREP Prototype: Semantic Code Analysis Dashboard

This project is a prototype for a **Semantic Code Analysis** system. It goes beyond simple static analysis by using **Machine Learning** to understand the semantic meaning of code files, cluster them by functionality, and assess their quality based on consistency with the codebase.

## Key Features

### 1. Semantic Code Embeddings (CodeBERT)
We use **[Microsoft CodeBERT](https://github.com/microsoft/CodeBERT)**, a pre-trained bimodal model (programming language + natural language), to generate dense vector embeddings for each code file. This allows the system to understand code semantics, not just syntax.

### 2. Semantic Clustering
Using **K-Means Clustering** on the generated embeddings, the system automatically groups similar files together. This helps in understanding the project structure and identifying related components (e.g., grouping all UI components, or all API handlers).

### 3. Semantic Quality Analysis (Anomaly Detection)
We employ **Isolation Forest**, an anomaly detection algorithm, to identify "outliers" in the codebase.
-   **Quality Score (0-100)**: Each file is assigned a score.
-   **High Score**: Indicates the file is semantically consistent with the rest of the project (e.g., standard boilerplate, common patterns).
-   **Low Score**: Indicates the file is semantically unique or anomalous. This often points to:
    -   Complex or unique algorithms.
    -   Code that deviates from project norms.
    -   Potential bugs or areas requiring review.

### 4. Modern Dashboard
A "sober" and elegant React-based dashboard to visualize the analysis results, featuring a dark theme and card-based layout.

## Architecture

The system is composed of four microservices orchestrated via Docker Compose:

1.  **Dashboard (`/dashboard`)**: A React (Vite) frontend that provides the user interface.
2.  **API (`/api`)**: A FastAPI orchestrator that manages the analysis workflow.
3.  **Crawler (`/crawler`)**: A FastAPI service that clones GitHub repositories and extracts file content.
4.  **Analyzer (`/analyzer`)**: The core ML service.
    -   **Stack**: Python, PyTorch, Transformers, Scikit-learn.
    -   **Model**: `microsoft/codebert-base`.
    -   **Logic**: Generates embeddings -> K-Means Clustering -> Isolation Forest Anomaly Detection.

## Getting Started

### Prerequisites
-   Docker
-   Docker Compose

### Running the Project

1.  Clone this repository.
2.  Build and start the services:
    ```bash
    docker-compose up --build
    ```
    *Note: The first build may take a few minutes as it downloads the PyTorch and Transformers dependencies.*

3.  Open the dashboard:
    [http://localhost:3000](http://localhost:3000)

4.  Enter a public GitHub repository URL (e.g., `https://github.com/fastapi/fastapi`) and click **Analyze**.

## Tech Stack
-   **Frontend**: React, Vite, Vanilla CSS (Dark Theme)
-   **Backend**: FastAPI (Python)
-   **ML/AI**: PyTorch, Hugging Face Transformers (CodeBERT), Scikit-learn (KMeans, IsolationForest)
-   **Infrastructure**: Docker, Docker Compose
