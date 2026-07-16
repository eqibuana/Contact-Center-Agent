import os
from file_loader import load_file
from chunk_engine import chunk_documents
from vectore_store import store_vectors

# DATA_FOLDER = r"/app/knowledge_store/raw"
DATA_FOLDER = r"/app/knowledge_store/raw"

# DATA_FOLDER = r"D:/eqibuana/machine learning/contact-center-agent/knowledge_store/raw"

def run_ingestion():

    all_chunks = []

    for root, dirs, files in os.walk(DATA_FOLDER):

        for file in files:

            path = os.path.join(root, file)

            print("Processing:", path)

            elements = load_file(path)

            chunks = chunk_documents(elements)

            all_chunks.extend(chunks)

    store_vectors(all_chunks)

    print("Vector database created.")
    

if __name__ == "__main__":
    run_ingestion()