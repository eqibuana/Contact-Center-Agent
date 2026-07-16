# from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

def store_vectors(docs):

    if not docs:
        print("No documents to store in vector DB.")
        return None

    embeddings = HuggingFaceEmbeddings(
        # multi language modelling
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        # model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    db = FAISS.from_documents(docs, embeddings)
    db.save_local("/app/knowledge_store/vector_db/faiss_index")

    # db.save_local("D:/eqibuana/machine learning/contact-center-agent/knowledge_store/vector_db/faiss_index")
    # SAVE_PATH = "D:/eqibuana/machine learning/contact-center-agent/knowledge_store/vector_db/faiss_index"
    # print(f"Saved {len(docs)} chunks to {SAVE_PATH}")
    return db

# from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings


# def store_vectors(docs):

#     embeddings = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/all-MiniLM-L6-v2"
#     )

#     db = FAISS.from_documents(docs, embeddings)

#     db.save_local("knowledge_store/faiss_index")

#     return db