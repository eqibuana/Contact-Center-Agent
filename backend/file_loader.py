# import os
# import pandas as pd
# from unstructured.partition.auto import partition


# def load_file(file_path):

#     ext = os.path.splitext(file_path)[1].lower()

#     elements = []

#     # Excel support
#     if ext in [".xls", ".xlsx"]:

#         excel = pd.ExcelFile(file_path)

#         for sheet in excel.sheet_names:

#             df = excel.parse(sheet)

#             table_text = df.to_string(index=False)

#             elements.append({
#                 "type": "table",
#                 "content": table_text,
#                 "metadata": {
#                     "source": file_path,
#                     "sheet": sheet
#                 }
#             })

#         return elements

#     # Other documents (PDF, DOCX, PPTX, HTML, images)
#     elements = partition(
#         filename=file_path,
#         strategy="fast"
#         # strategy="hi_res",
#         # infer_table_structure=True
#     )

#     return elements

import os
import pandas as pd
from unstructured.partition.auto import partition


def load_file(file_path):

    ext = os.path.splitext(file_path)[1].lower()

    elements = []

    # Excel support
    if ext in [".xls", ".xlsx"]:

        excel = pd.ExcelFile(file_path)

        for i, sheet in enumerate(excel.sheet_names):

            df = excel.parse(sheet)

            table_text = df.to_string(index=False)

            elements.append({
                "category": "Table",                        # ← was "type", now matches chunk_documents
                "content": table_text,
                "metadata": {
                    "filename": file_path,                  # ← was "source", now matches chunk_documents
                    "page_number": i + 1,                   # ← added, each sheet = 1 page
                    "sheet": sheet
                }
            })

        return elements

    # Other documents (PDF, DOCX, PPTX, HTML, images)
    elements = partition(
        filename=file_path,
        strategy="fast"
    )

    return elements