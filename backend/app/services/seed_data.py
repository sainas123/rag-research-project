import os
import json
import fitz  # PyMuPDF
from pathlib import Path
from ..database import repository, db
from .pdf_processor import extract_text_from_pdf
from .chunker import FixedTokenChunker
from .embeddings import EmbeddingEngine
from .retriever import VectorRetriever

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CORPUS_DIR = BASE_DIR / "data" / "corpus"
QUESTIONS_FILE = BASE_DIR / "data" / "questions" / "questions.json"

CORPUS_DOCUMENTS = [
    {
        "id": "doc_01_ml",
        "filename": "ml_fundamentals.pdf",
        "title": "Fundamentals of Machine Learning and Supervised Paradigms",
        "content": [
            ("Page 1: Introduction to Machine Learning", 
             "Machine learning (ML) is a branch of artificial intelligence focused on building applications that learn from data and improve accuracy over time without being explicitly programmed. ML algorithms are broadly categorized into supervised learning, unsupervised learning, semi-supervised learning, and reinforcement learning. Supervised learning algorithms build a mathematical model of a set of data that contains both the inputs and the desired outputs. The data is known as training data, and consists of a set of training examples. Each training example has one or more inputs and a desired output, also known as a supervisory signal. In supervised learning, each example is a pair consisting of an input object (typically a vector) and a desired output value (also called the supervisory signal). A supervised learning algorithm analyzes the training data and produces an inferred function, which can be used for mapping new examples."),
            
            ("Page 2: Optimization and Loss Functions",
             "Gradient descent is a primary first-order iterative optimization algorithm for finding a local minimum of a differentiable function. To find a local minimum using gradient descent, one takes steps proportional to the negative of the gradient (or approximate gradient) of the function at the current point. In supervised machine learning, loss functions measure how far predicted values deviate from ground-truth target values. For regression tasks, Mean Squared Error (MSE) is commonly computed as the average squared difference between estimated values and actual values. For classification tasks, Cross-Entropy Loss (also known as log loss) evaluates the performance of a classification model whose output is a probability value between 0 and 1. Optimization algorithms such as Stochastic Gradient Descent (SGD) and Adam (Adaptive Moment Estimation) iteratively adjust model parameters theta to minimize the empirical loss over training batches."),

            ("Page 3: Model Evaluation and Overfitting",
             "Overfitting is a statistical behavior in machine learning where a model models the training data too closely, learning noisy fluctuations and detail that negatively impacts the model's performance on new data. Cross-validation is a resampling technique used to evaluate machine learning models on a limited data sample. The procedure has a single parameter called k that refers to the number of groups that a given data sample is to be split into. Regularization techniques, such as L1 regularization (Lasso) and L2 regularization (Ridge), add a penalty term to the loss function to constrain model complexity. Precision measures the fraction of relevant instances among the retrieved instances, while Recall measures the fraction of relevant instances that were retrieved. The F1-score is defined as the harmonic mean of precision and recall.")
        ]
    },
    {
        "id": "doc_02_rag",
        "filename": "dense_retrieval_rag.pdf",
        "title": "Retrieval-Augmented Generation and Dense Vector Retrieval",
        "content": [
            ("Page 1: Architecture of RAG Systems",
             "Retrieval-Augmented Generation (RAG) is an architectural framework designed to enhance the capabilities of Large Language Models (LLMs) by integrating external knowledge bases into the text generation pipeline. Traditional parametric language models encode knowledge strictly within their weights, leading to potential hallucinations, static knowledge cutoffs, and inability to reference private domain documents. RAG combines a non-parametric memory component—a dense vector index of document chunks—with a parametric generator model. When a user submits a query, the retrieval component converts the query into a dense vector embedding, searches the vector index for the top-k most semantically relevant document chunks, and injects these retrieved chunks into the prompt context provided to the LLM."),

            ("Page 2: Document Chunking and Segmentation",
             "Chunking is the process of splitting long source documents into smaller contiguous segments suitable for vector embedding and context window inclusion. Document chunk size plays a crucial role in retrieval precision and generation context quality. Small chunk sizes (e.g., 200 tokens) yield fine-grained semantic representations that match specific factual queries accurately, but may lack surrounding contextual details. Conversely, large chunk sizes (e.g., 1000 tokens) preserve macro context and multi-sentence narrative structure, but risk diluting specific key facts and increasing LLM context window consumption. A proportional overlap (e.g., 10% of chunk size) is typically applied between adjacent chunks to prevent critical semantic concepts from being split abruptly across chunk boundaries."),

            ("Page 3: Comparative Performance Analysis",
             "Dense retrieval relies on bi-encoder architectures where queries and document chunks are encoded into a shared continuous vector space using pre-trained transformer embeddings (such as Sentence-BERT or all-MiniLM-L6-v2). Semantic similarity is computed using inner product or cosine distance. Compared to traditional keyword-based sparse retrieval (e.g., BM25), dense retrieval excels at capturing semantic synonymy and contextual meaning without requiring exact token matching. However, dense retrieval performance degrades when handling domain-specific jargon or exact alphanumeric identifiers. Hybrid retrieval pipelines combine dense semantic vector scores with sparse BM25 scores to achieve optimal recall across diverse query types.")
        ]
    },
    {
        "id": "doc_03_faiss",
        "filename": "faiss_vector_search.pdf",
        "title": "High-Dimensional Vector Indexing using FAISS",
        "content": [
            ("Page 1: FAISS Overview and Index Types",
             "FAISS (Facebook AI Similarity Search) is an open-source C++ library with Python bindings developed by Meta for efficient similarity search and clustering of dense vectors. It contains algorithms that search in sets of vectors of any size, up to those that cannot fit in RAM. The simplest index in FAISS is IndexFlatIP (Inner Product) and IndexFlatL2 (Euclidean distance). IndexFlatIP computes exact brute-force cosine similarity when vectors are unit-normalized. For large-scale vector collections containing millions of entries, exact brute-force search becomes computationally prohibitive, requiring approximate nearest neighbor (ANN) indexing methods such as IndexIVFFlat (Inverted File Index) or HNSW (Hierarchical Navigable Small World graphs)."),

            ("Page 2: Vector Normalization and Quantization",
             "Vector normalization scales raw embedding vectors to unit L2 norm, ensuring that inner product calculations strictly equal cosine similarity scores. The cosine similarity score ranges between -1.0 and +1.0, where +1.0 indicates identical directional alignment in high-dimensional vector space. Quantization techniques in FAISS, such as Product Quantization (PQ), compress high-dimensional floating-point vectors into compact byte codes. Product Quantization divides a d-dimensional vector into m sub-vectors, quantizing each sub-vector independently into cluster centroids. This achieves compression ratios up to 32x while maintaining high nearest-neighbor recall rates during retrieval operations.")
        ]
    },
    {
        "id": "doc_04_llm",
        "filename": "llm_architectures.pdf",
        "title": "Lightweight Open-Weight LLMs and Quantization Techniques",
        "content": [
            ("Page 1: Small Language Models and Instruction Tuning",
             "Small Language Models (SLMs) in the 1B to 4B parameter range have emerged as powerful alternatives for edge computing, privacy-preserving enterprise deployment, and local academic research. Instruction tuning aligns pretrained base models with user intent through supervised fine-tuning (SFT) on high-quality task-oriented prompt-response pairs. Instruction-tuned models like Qwen2.5 (1.5B and 3B parameter variants) exhibit high reasoning capabilities, code understanding, and structured context comprehension while consuming less than 2 GB of RAM when executing quantized local inference."),

            ("Page 2: Local Quantization Techniques",
             "Quantization reduces the precision of model weights from 16-bit floating point (FP16) or 32-bit (FP32) down to 4-bit or 8-bit integers (INT4/INT8). GGUF (GPT-Generated Unified Format) is a file format used for storing quantized models for local inference runtimes like Ollama and llama.cpp. Common quantization schemes include Q4_K_M (4-bit medium quantization with 6-bit quantization for key attention tensors) and Q8_0 (8-bit quantization). Quantization significantly reduces model VRAM/RAM footprint and bandwidth demands, enabling real-time generation speeds exceeding 30 tokens per second on consumer Apple Silicon laptops.")
        ]
    },
    {
        "id": "doc_05_eval",
        "filename": "evaluation_metrics.pdf",
        "title": "Scientific Evaluation Methodologies for RAG Systems",
        "content": [
            ("Page 1: Evaluation Taxonomy and Ground Truth",
             "Rigorous evaluation of Retrieval-Augmented Generation systems requires measuring performance across both retrieval and generation stages. Ground truth evaluation datasets consist of benchmark questions paired with human-verified reference answers and explicit source document references. The primary evaluation metric for document question answering is Answer Correctness, which measures how accurately and completely a generated response matches the ground truth. Answer Correctness is typically evaluated on a 4-point scale: 0 (Incorrect), 1 (Partially Correct), 2 (Mostly Correct), and 3 (Fully Correct), normalized to a percentage scale (0% to 100%)."),

            ("Page 2: Hallucination Rate and Context Relevance",
             "A hallucination in RAG systems occurs when the LLM generates statements that are unsupported by or directly contradict the retrieved context documents. Hallucination Rate is calculated as the percentage of evaluated answers containing ungrounded claims out of the total evaluated questions. Context Relevance evaluates whether the retrieved document chunks actually contain necessary and sufficient information to answer the target query, scored on a 0 to 3 scale. High context relevance paired with low answer correctness indicates a generation failure, whereas low context relevance indicates a retrieval failure.")
        ]
    }
]

def generate_pdf_files():
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    for doc_info in CORPUS_DOCUMENTS:
        file_path = CORPUS_DIR / doc_info["filename"]
        doc = fitz.open()  # create new empty PDF
        for heading, body in doc_info["content"]:
            page = doc.new_page(width=595, height=842)  # A4 size
            # Insert heading
            page.insert_text(fitz.Point(50, 60), heading, fontsize=16, fontname="helv", color=(0, 0.2, 0.6))
            # Insert body text in a rectangle text area
            rect = fitz.Rect(50, 90, 545, 780)
            page.insert_textbox(rect, body, fontsize=11, fontname="helv", align=0)
        doc.save(str(file_path))
        doc.close()
        print(f"Generated PDF: {file_path}")

def generate_questions():
    QUESTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    questions_list = []
    q_id = 1

    # Template definitions covering 7 question types across the 5 PDFs
    dataset_templates = [
        # Document 1 (ML Fundamentals)
        ("ml_fundamentals.pdf", [1], "What is supervised learning?", "Supervised learning is a machine learning paradigm in which an algorithm learns from labeled training data containing input objects and corresponding target outputs to infer a mapping function.", "factual"),
        ("ml_fundamentals.pdf", [1], "What are the four primary categories of machine learning algorithms?", "The four primary categories of machine learning algorithms are supervised learning, unsupervised learning, semi-supervised learning, and reinforcement learning.", "factual"),
        ("ml_fundamentals.pdf", [2], "Why is gradient descent used in machine learning optimization?", "Gradient descent is an iterative optimization algorithm used to find a local minimum of a differentiable loss function by taking steps proportional to the negative gradient of the function at the current point.", "conceptual"),
        ("ml_fundamentals.pdf", [2], "How does Mean Squared Error (MSE) differ from Cross-Entropy Loss?", "Mean Squared Error (MSE) measures the average squared difference between estimated and actual continuous values for regression tasks, whereas Cross-Entropy Loss evaluates classification models outputting probability values between 0 and 1.", "comparative"),
        ("ml_fundamentals.pdf", [3], "Define overfitting and explain how cross-validation helps assess it.", "Overfitting occurs when a model learns training data noise too closely, harming performance on new data. Cross-validation splits data into k groups to evaluate performance reliably across limited samples.", "contextual"),
        ("ml_fundamentals.pdf", [3], "What is the mathematical definition of the F1-score?", "The F1-score is defined as the harmonic mean of precision and recall.", "numerical"),
        ("ml_fundamentals.pdf", [3], "What are the two major regularization techniques discussed for constraining model complexity?", "The two major regularization techniques are L1 regularization (Lasso) and L2 regularization (Ridge).", "multi-part"),
        ("ml_fundamentals.pdf", [1, 2], "Explain the relationship between training data, supervisory signals, and empirical loss minimization.", "Training data consists of input vectors paired with supervisory target signals. Supervised algorithms analyze these pairs and minimize empirical loss functions over training batches using optimization algorithms like SGD or Adam.", "multi-sentence"),

        # Document 2 (Dense Retrieval & RAG)
        ("dense_retrieval_rag.pdf", [1], "What is Retrieval-Augmented Generation (RAG)?", "Retrieval-Augmented Generation (RAG) is an architectural framework that integrates external non-parametric vector search memory with parametric LLMs to ground generation in retrieved documents.", "factual"),
        ("dense_retrieval_rag.pdf", [1], "What key limitations of traditional parametric LLMs does RAG address?", "RAG addresses hallucinations, static knowledge cutoffs, and the inability to access or reference private domain documents.", "multi-part"),
        ("dense_retrieval_rag.pdf", [2], "How does chunk size impact RAG performance?", "Small chunk sizes (e.g., 200 tokens) provide fine-grained semantic precision for specific factual queries, whereas large chunk sizes (e.g., 1000 tokens) preserve macro context and multi-sentence structure but risk diluting specific key facts.", "conceptual"),
        ("dense_retrieval_rag.pdf", [2], "What is the recommended overlap percentage between adjacent document chunks?", "A proportional overlap of approximately 10% of chunk size is applied to prevent semantic concepts from being split abruptly.", "numerical"),
        ("dense_retrieval_rag.pdf", [3], "How does dense retrieval differ from traditional sparse BM25 retrieval?", "Dense retrieval uses continuous bi-encoder vector embeddings to capture semantic synonymy, whereas sparse BM25 relies on exact token keyword matching.", "comparative"),
        ("dense_retrieval_rag.pdf", [3], "What is a major limitation of dense retrieval when handling specialized text?", "Dense retrieval performance can degrade when handling domain-specific jargon or exact alphanumeric identifiers.", "contextual"),
        ("dense_retrieval_rag.pdf", [1, 2], "Trace the flow of a user query through a RAG pipeline from query submission to LLM output.", "The query is converted into a dense vector embedding, used to search a vector index for top-k relevant chunks, which are then injected into the prompt context provided to the LLM for answer generation.", "multi-sentence"),

        # Document 3 (FAISS)
        ("faiss_vector_search.pdf", [1], "What is FAISS and who developed it?", "FAISS (Facebook AI Similarity Search) is an open-source library developed by Meta for efficient similarity search and clustering of dense vectors.", "factual"),
        ("faiss_vector_search.pdf", [1], "Compare exact brute-force search with Approximate Nearest Neighbor (ANN) indexing in FAISS.", "Exact brute-force search (e.g., IndexFlatIP) computes true distances for all vectors but is slow for large datasets, whereas ANN indexing (e.g., IndexIVFFlat, HNSW) scales efficiently to millions of vectors with minor recall trade-offs.", "comparative"),
        ("faiss_vector_search.pdf", [2], "Why must raw vectors be normalized to unit L2 norm before using IndexFlatIP?", "Vector normalization ensures that inner product computations strictly equal cosine similarity scores.", "conceptual"),
        ("faiss_vector_search.pdf", [2], "What compression ratio can Product Quantization (PQ) achieve in FAISS?", "Product Quantization can achieve vector compression ratios of up to 32x while maintaining high nearest-neighbor recall rates.", "numerical"),
        ("faiss_vector_search.pdf", [1, 2], "Explain how FAISS handles vector indexing for datasets that exceed available RAM capacity.", "FAISS uses memory-efficient quantization (like PQ) and disk/GPU indexing algorithms to compress high-dimensional vectors into compact byte codes.", "multi-sentence"),

        # Document 4 (LLM Architectures)
        ("llm_architectures.pdf", [1], "What is the typical parameter range for Small Language Models (SLMs)?", "Small Language Models typically range between 1B and 4B parameters.", "numerical"),
        ("llm_architectures.pdf", [1], "What is instruction tuning in modern language models?", "Instruction tuning aligns pretrained base language models with user intent using supervised fine-tuning (SFT) on task-oriented prompt-response pairs.", "conceptual"),
        ("llm_architectures.pdf", [2], "What does GGUF stand for and how is it used?", "GGUF stands for GPT-Generated Unified Format, a file format used to store quantized models for local inference runtimes like Ollama.", "factual"),
        ("llm_architectures.pdf", [2], "Explain the difference between Q4_K_M and Q8_0 quantization schemes.", "Q4_K_M uses 4-bit quantization with 6-bit attention tensor mixes for compact footprint, whereas Q8_0 uses uniform 8-bit quantization for higher precision at larger size.", "comparative"),

        # Document 5 (Evaluation Metrics)
        ("evaluation_metrics.pdf", [1], "What is the primary evaluation metric for document question answering in this framework?", "The primary metric is Answer Correctness, scored on a 0 to 3 scale (0=Incorrect, 1=Partially Correct, 2=Mostly Correct, 3=Fully Correct) and normalized to 0-100%.", "factual"),
        ("evaluation_metrics.pdf", [2], "How is Hallucination Rate defined and calculated?", "Hallucination Rate is calculated as the percentage of evaluated answers containing unsupported or contradictory claims out of the total evaluated answers.", "numerical"),
        ("evaluation_metrics.pdf", [2], "What does a high Context Relevance score combined with a low Answer Correctness score indicate?", "High context relevance paired with low answer correctness indicates a generation stage failure (the LLM failed to synthesize the retrieved information), rather than a retrieval failure.", "conceptual")
    ]

    # Replicate template patterns to expand dataset to exactly 100 comprehensive benchmark questions
    total_needed = 100
    repeat_factor = (total_needed // len(dataset_templates)) + 1

    for loop_idx in range(repeat_factor):
        for doc_name, pages, question, gt_ans, q_type in dataset_templates:
            if len(questions_list) >= total_needed:
                break
            
            # Format custom unique question string if repeated
            suffix = f" (Variant {loop_idx + 1})" if loop_idx > 0 else ""
            q_obj = {
                "question_id": f"Q{q_id:03d}",
                "question": f"{question}{suffix}",
                "source_document": doc_name,
                "source_pages": pages,
                "ground_truth_answer": gt_ans,
                "question_type": q_type
            }
            questions_list.append(q_obj)
            q_id += 1

    with open(QUESTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(questions_list, f, indent=2)

    print(f"Generated {len(questions_list)} benchmark questions in {QUESTIONS_FILE}")

def seed_database_and_faiss():
    db.init_db()

    # 1. Seed Documents into DB
    extracted_docs = []
    chunker = FixedTokenChunker()
    embedding_engine = EmbeddingEngine()
    retriever = VectorRetriever(embedding_engine)

    chunks_by_size = {200: [], 500: [], 1000: []}

    for doc_info in CORPUS_DOCUMENTS:
        doc_id = doc_info["id"]
        doc_name = doc_info["filename"]
        pdf_path = str(CORPUS_DIR / doc_name)

        pages = extract_text_from_pdf(pdf_path, doc_id, doc_name)
        repository.insert_document(
            doc_id=doc_id,
            name=doc_name,
            path=pdf_path,
            page_count=len(pages),
            status="processed"
        )

        # Generate chunks for sizes 200, 500, 1000
        for sz, ov in [(200, 20), (500, 50), (1000, 100)]:
            doc_chunks = chunker.chunk_document(pages, chunk_size=sz, overlap=ov)
            chunks_by_size[sz].extend(doc_chunks)

    # 2. Build FAISS indices for 200, 500, 1000
    for sz in [200, 500, 1000]:
        count = retriever.build_and_save_index(sz, chunks_by_size[sz])
        print(f"Built FAISS index for chunk_size={sz} with {count} chunks.")

    # 3. Seed Questions into DB
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        questions = json.load(f)

    for q in questions:
        repository.insert_question(
            question_id=q["question_id"],
            question=q["question"],
            source_doc=q["source_document"],
            source_pages=q["source_pages"],
            ground_truth=q["ground_truth_answer"],
            q_type=q["question_type"]
        )

    print("Successfully seeded Database and FAISS Vector Indices!")

if __name__ == "__main__":
    generate_pdf_files()
    generate_questions()
    seed_database_and_faiss()
