import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("MODEL_NAME", "llama-3.1-8b-instant")
PDF_PATH = os.getenv("PDF_PATH", "./reflexion.pdf")

chat_model = ChatGroq(model=MODEL, api_key=GROQ_API_KEY)

# Initialize Groq chat model
SYSTEM_PROMPT = "You are very smart at everything. Answer the following Question concisely using the provided context."
chat_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("user", "Question: {question}\nContext: {context}")
])

# Load PDF and split into chunks
def load_and_split_pdf(pdf_path=PDF_PATH):
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_documents(documents)
    return chunks

# Create vectorstore
def get_vectorstore(pdf_path=PDF_PATH):
    try:
        chunks = load_and_split_pdf(pdf_path)
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vectorstore = Chroma.from_documents(documents=chunks, embedding=embeddings)
        return vectorstore
    except Exception as e:
        print(f"Error creating vectorstore: {e}")
        return None

def generate_response(user_input: str) -> dict:
    try:
        vectorstore = get_vectorstore()
        if vectorstore is None:
            return {"answer": "Error: Failed to load document", "sources": ""}

        # Retrieve with scores
        docs_with_scores = vectorstore.similarity_search_with_score(user_input, k=3)

        # LOWER threshold to something realistic for MiniLM
        threshold = 0.45  
        filtered_docs = [doc for doc, score in docs_with_scores if score >= threshold]

        # ✅ If no matches → DO NOT call LLM
        if not filtered_docs:
            return {
                "answer": "The document does not contain information about this question.",
                "sources": ""
            }

        context = " ".join([doc.page_content for doc in filtered_docs])
        prompt = chat_prompt.format(question=user_input, context=context)

        response = chat_model.invoke(prompt)
        answer = response.content

        # Extract sources cleanly
        seen = set()
        clean_sources = []
        for doc in filtered_docs:
            source = doc.metadata.get("source", "unknown source")
            page = doc.metadata.get("page", None)
            formatted_source = f"{source}, page {page + 1}" if page is not None else source
            if formatted_source not in seen:
                seen.add(formatted_source)
                clean_sources.append(formatted_source)

        sources_text = "\n".join(clean_sources)

        return {"answer": answer, "sources": sources_text}

    except Exception as e:
        return {"answer": f"Error generating response: {str(e)}", "sources": ""}




# Example usage
if __name__ == "__main__":
    question = "Explain the main idea of the document."
    answer = generate_response(question)
    print("Answer:\n", answer)
