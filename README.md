# ARTIST - ARgumentative wriTIng SupporT

<div align="center">
    <img src="utilities/templates/artist8.png" width="800px" />
</div>

# Motivation

The framework provides **visual feedback on the quality of student-written argumentative essays**. By mining
*argumentative components* and their *relationships* and assessing a set of different *quality dimensions* of the
written text, it provides continuous and adaptive feedback to the user.

Type of Feedback:

* **In-text highlighting** of argumentative components (major claims, claims and premises)
* **Graph-based visualization** of argumentative relationships (support)
* **Chart-based visualization** of quality dimensions (coherence and persuasiveness)

# Usage

This video demonstrates the usage of artist:

[![ARTIST Demo Video](https://img.youtube.com/vi/fOs2EcWd7fU/maxresdefault.jpg)](https://www.youtube.com/watch?v=fOs2EcWd7fU)


# Contributors (alphabetical order)

- Christina Niklaus
- Thomas Huber

# Installation

1. Set up `.env` file
    - take a look at the `.env.example` file and create a new `.env` file with the necessary environment variables.

2. Build the Docker image:
   ```bash
   docker build -t artist .
   ```

3. Run the Docker container:
   ```bash
    docker run -p artist
    ```

4. Access the application:
   Open your web browser and go to `http://localhost:8000` to access the ARTIST application.