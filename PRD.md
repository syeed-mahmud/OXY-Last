
## 🧩 Product Requirements Document (PRD)

### 📌 Project Title:  
**RAG-Based Intelligent QA System for Legal and Equipment Verification**

---

### 🎯 Objective  
Develop a Retrieval-Augmented Generation (RAG) application that supports:
1. Internal Q/A over legal and official documents.
2. Verification of equipment and safety compliance during tender evaluation.

---

### ✅ Use Cases

#### **Use Case 01: Internal Legal Q/A**
- **Functionality**: Answer queries related to laws, regulations, and official documents.
- **Data Source**: Curated legal documents and policy files.
- **Goal**: Accelerate internal decision-making and ensure legal compliance and adhere company policies. Will return reply with citing the source amd the data.

#### **Use Case 02: Tender & Equipment Safety Verification**
- **Functionality**:
  - Upon receiving a tender, verify if listed equipment (e.g., drills, vehicles) meets operational and safety requirements.
  - Identify missing items and request additional information.
  - Analyze company documents and safety manuals.
  - Retrieve and summarize past incidents in similar environments.
  - Provide actionable safety recommendations and legal insights.
- **Goal**: Ensure operational readiness and legal safety compliance. ill return reply with citing the source and the data.

---

### 🛠️ Technology Stack

| Component                  | Tool/Framework         | Purpose                                      |
|---------------------------|------------------------|----------------------------------------------|
| **LLM Framework**         | LangChain              | Orchestrate RAG pipeline and tool chaining   |
| **Model Backend**         | PyTorch                | Fine-tune or serve custom LLMs               |
| **Retrieval Engine**      | Vector Database (e.g., FAISS, Weaviate, or Qdrant) | Store and retrieve document embeddings |
| **Embedding Model**       | SentenceTransformers / HuggingFace Transformers | Generate dense vector representations |
| **Document Loader**       | LangChain CSV Loader   | Read and parse CSV files for structured data |
| **Data Format**           | CSV, PDF, DOCX         | Legal docs, equipment specs, incident logs   |
| **Storage**               | Local DB / Cloud Storage | Store manuals and safety documents         |

---

### 🔄 Pipeline Overview

1. **Document Ingestion**
   - Load CSVs using LangChain’s `CSVLoader`.
   - Parse PDFs and DOCX files using LangChain’s document loaders.

2. **Embedding & Indexing**
   - Convert documents to embeddings using SentenceTransformers.
   - Store embeddings in a vector database for fast retrieval.

3. **Query Handling**
   - User query passed to LangChain agent.
   - Relevant documents retrieved via similarity search.
   - LLM generates grounded response using retrieved context.

4. **Post-Processing**
   - Include incident summaries, legal implications, and safety recommendations.
   - Optionally reflect insights to external systems (e.g., Oxy).

---

### 🛡️ Compliance & Ethics

- Ensure Responsible AI practices.
- Adhere to Human Rights and Humanitarian Law standards.
- Include human-in-the-loop review for sensitive decisions.
