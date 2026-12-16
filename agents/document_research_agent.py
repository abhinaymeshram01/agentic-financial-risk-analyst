from pathlib import Path
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from config.llm import get_embeddings, get_llm
import hashlib

DOCUMENTS_DIR = Path("data/documents")
CHROMA_DIR = Path("chroma_db")
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

def load_pdf_documents():
    """Load all PDF documents from the documents directory."""

    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = list(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF documents found in {DOCUMENTS_DIR}"
        )
    documents = []

    for pdf_file in pdf_files:
        loader = PyMuPDFLoader(str(pdf_file))
        loaded_docs = loader.load()

        for doc in loaded_docs:
            doc.metadata["source"] = pdf_file.name

        documents.extend(loaded_docs)

    print(f"Loaded {len(documents)} pages from {len(pdf_files)} PDF files.")

    return documents

def split_documents(documents):
    """Split loaded documents into smaller overlapping chunks."""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    print(f"Created {len(chunks)} document chunks.")

    return chunks

def create_vector_store(chunks):
    """Create or resume ChromaDB indexing using deterministic IDs."""

    if not chunks:
        raise ValueError("No document chunks provided.")

    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name="financial_documents",
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    batch_size = 64

    for start in range(0, len(chunks), batch_size):

        batch = chunks[start:start + batch_size]
        batch_ids = []

        for index, chunk in enumerate(batch, start=start):

            source = chunk.metadata.get("source", "unknown")
            page = chunk.metadata.get("page", -1)

            unique_key = (
                f"{source}|{page}|{index}|{chunk.page_content}"
            )

            chunk_id = hashlib.sha256(
                unique_key.encode("utf-8")
            ).hexdigest()

            chunk.metadata["chunk_index"] = index
            batch_ids.append(chunk_id)

        vector_store.add_documents(
            documents=batch,
            ids=batch_ids
        )

        completed = min(start + batch_size, len(chunks))

        print(f"Indexed {completed}/{len(chunks)} chunks.")

    print("ChromaDB indexing completed successfully.")

    return vector_store

def retrieve_relevant_documents(
    question: str,
    vector_store: Chroma,
    k: int = 4
):
    """Retrieve the most relevant document chunks for a question."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )

    relevant_docs = retriever.invoke(question)

    print(f"Retrieved {len(relevant_docs)} relevant chunks.")

    return relevant_docs

def generate_document_answer(question: str, relevant_docs: list):
    """Generate an answer grounded in retrieved document content."""

    if not relevant_docs:
        return {
            "answer": "No relevant information was found in the documents.",
            "sources": []
        }

    context_parts = []
    sources = []

    for doc in relevant_docs:
        source = doc.metadata.get("source", "Unknown source")
        page = doc.metadata.get("page", "Unknown page")

        context_parts.append(
            f"Source: {source}, Page: {page}\n"
            f"Content: {doc.page_content}"
        )

        sources.append({
            "source": source,
            "page": page
        })

    context = "\n\n".join(context_parts)

    llm = get_llm()

    prompt = f"""
    You are a financial document research analyst.

    Answer the user's question using ONLY the supplied document context.

    Rules:
    1. Do not invent facts or figures.
    2. If the answer is not available in the context, explicitly say so.
    3. Explain the relevant information clearly.
    4. Cite source filenames and page numbers.
    5. Distinguish direct document statements from your interpretation.

    DOCUMENT CONTEXT:
    {context}

    USER QUESTION:
    {question}

    Provide a clear, evidence-based answer.
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content[0]['text'],
        "sources": sources
    }

def index_documents():
    """Load, split, and index PDF documents in ChromaDB."""

    documents = load_pdf_documents()
    chunks = split_documents(documents)
    vector_store = create_vector_store(chunks)

    return vector_store

def run_document_research(user_query: str) -> dict:
    """Execute the complete document research workflow."""

    if not user_query.strip():
        raise ValueError("User query cannot be empty.")

    vector_store = Chroma(
        collection_name="financial_documents",
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR)
    )

    if vector_store._collection.count() == 0:
        raise ValueError(
            "No documents indexed. Run index_documents() first."
        )

    relevant_docs = retrieve_relevant_documents(
        question=user_query,
        vector_store=vector_store,
        k=4
    )

    answer = generate_document_answer(
        question=user_query,
        relevant_docs=relevant_docs
    )

    return {
        "agent": "document_research",
        "query": user_query,
        "results": answer
    }

if __name__ == "__main__":

    print("\n========== DOCUMENT RESEARCH TEST ==========")

    # Step 1: Load PDF documents
    documents = load_pdf_documents()

    print("\nFirst page preview:")
    print(documents[0].page_content[:500])

    # Step 2: Split documents
    chunks = split_documents(documents)

    print("\nFirst chunk preview:")
    print(chunks[0].page_content[:500])

    # Step 3: Create ChromaDB index
    print("\nCreating ChromaDB vector index...")

    vector_store = create_vector_store(chunks)

    print("Total indexed chunks:", vector_store._collection.count())

    print("\n========== TEST COMPLETED ==========")
    print("\n========== RETRIEVAL QUALITY TEST ==========")

    vector_store = Chroma(
        collection_name="financial_documents",
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR)
    )

    print("Total stored chunks:", vector_store._collection.count())

    question = (
        "What are the minimum capital requirements "
        "for credit risk under Basel III?"
    )

    docs = vector_store.similarity_search(question, k=5)

    for i, doc in enumerate(docs, start=1):
        print(f"\n--- Result {i} ---")
        print("Source:", doc.metadata.get("source"))
        print("PDF page (zero-based):", doc.metadata.get("page"))
        print("Text:", doc.page_content[:500])