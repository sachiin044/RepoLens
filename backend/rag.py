# backend/rag.py

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from backend.followups import generate_followups


PROMPT = """
You are a senior software engineer.

Answer STRICTLY using the provided repository context.

Repository Context:
-------------------
{context}
-------------------

Question:
{question}

Explain clearly and technically.
"""


def ask_question(vectorstore, question: str):
    """
    Answer a question using the provided vectorstore.
    This function is intentionally STATELESS.
    """

    if vectorstore is None:
        return {
            "answer": "No repository indexed yet.",
            "follow_ups": []
        }

    # Retrieve relevant documents
    docs = vectorstore.similarity_search(question, k=20)

    if not docs:
        return {
            "answer": "No relevant context found in the repository.",
            "follow_ups": []
        }

    context = "\n\n".join(doc.page_content for doc in docs)

    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template=PROMPT
    )

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2
    )

    answer = llm.invoke(
        prompt.format(context=context, question=question)
    ).content

    followups = generate_followups(question, answer)

    return {
        "answer": answer,
        "follow_ups": followups
    }
