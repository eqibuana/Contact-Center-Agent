from langdetect import detect

def detect_language_node(state):

    lang = detect(state["question"])

    return {"language": lang}