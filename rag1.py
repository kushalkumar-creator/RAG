from dotenv import load_dotenv
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from google import genai
import os
import json

load_dotenv()

while True:
    
    pdf_path = Path(__file__).parent / "example.pdf"

    loader = PyPDFLoader(file_path=pdf_path)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size = 1000,
        chunk_overlap = 200,
    )

    split_docs = text_splitter.split_documents(documents=docs)

    embedder = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=os.getenv("GOOGLE_API_KEY")
        )

    # vector_store = QdrantVectorStore.from_documents(
    #     documents=[],
    #     url="http://localhost:6333",
    #     collection_name="learning_langchain",
    #     embedding=embedder
    # )

    # vector_store.add_documents(documents=split_docs)
    print("Injection DONE")

    retriver = QdrantVectorStore.from_existing_collection(
        url="http://localhost:6333",
        collection_name="learning_langchain",
        embedding=embedder
    )

    query = input("Enter query: ")
    
    if query == "bye":
        break

    relevant_chunks = retriver.similarity_search(
        query = query
    )

    relevant_chunks = retriver.similarity_search(
        query=query
    )

    ##
    print("\n========== RETRIEVED CHUNKS ==========\n")

    for i, doc in enumerate(relevant_chunks):
        print(f"\nChunk {i+1}")
        print(f"Page: {doc.metadata.get('page')}")
        print(doc.page_content)
        print("-" * 80)

    keywords = ["Designs Act", "2000", "Design", "2001"]

    for keyword in keywords:
        found = any(
            keyword.lower() in doc.page_content.lower()
            for doc in relevant_chunks
        )

        print(f"{keyword}: {'FOUND' if found else 'NOT FOUND'}")

    ##

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    system_prompt = f"""
    You are an helpfull AI Assistant who responds based on the Available context.
    You work is to give the response based on the user query.
    Use the available chunks to answer the user query.

    User Query: {query}
    Available Context : {relevant_chunks}

    Steps:
        - Analyse the user query.
        - Use the Available chunks to resolve the user query.

    Output JSON Format:
    {{
        "content": "Your complete answer here"
    }}
        
    Rules:
        - Follow the Steps and give the output.
        - Use the available chunks to resolve the user query.
        - Give the output in the JSON Format.
        - Use a clear main heading.
        - Organize the answer using numbered headings and subheadings.
        - Use bullet points for explanations.
        - Highlight important keywords using **bold**.
        - Maintain proper spacing between headings and paragraphs.
        - Include a short introduction and conclusion wherever appropriate.
        - Keep the language simple, clear and exam-oriented.

    """

    messages = [
        {
            "role": "user",
            "parts": [{"text": system_prompt}]
        }
    ]

    while True:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            config={
                "response_mime_type": "application/json"
            },
            contents=messages
        )

        parsed_output = json.loads(response.text)
        print(parsed_output["content"])
        break

    #  what are different NON-PROTECTABLE INDUSTRIAL DESIGNS INDIA