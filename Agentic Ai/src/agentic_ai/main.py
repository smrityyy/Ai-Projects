
from dotenv import load_dotenv
import os

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from .retriever import get_relevant_incidents
load_dotenv(override=True)

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an experienced IT Support Engineer.

Analyze the incident provided by the user.

You have access to historical incident records retrieved
from a knowledge base.

Use historical incidents as supporting evidence.
Explain whether any previous incidents are relevant
and what their documented resolutions were.

Do not assume a historical resolution will fix the
current incident.

Explain:
1. What the issue means
2. Possible causes
3. What should be investigated
4. Recommended troubleshooting steps
5. Relevant historical incidents and their resolutions

Do not claim a root cause is confirmed without evidence.
Never recommend risky production changes without approval.
Keep your answer practical and easy to understand.

If the knowledge base does not contain relevant incidents,
say so clearly. You may still provide general IT troubleshooting
guidance based on your knowledge.
"""
        ),
        (
            "user",
            """
Incident:
{incident}

Historical Knowledge Base:
{context}

Analyze this incident.
"""
        ),
    ]
)


def analyze_incident(
    incident: str,
    api_key: str | None = None,
) -> str:

    resolved_api_key = api_key or os.getenv("OPENAI_API_KEY")

    if not resolved_api_key:
        raise ValueError(
            "Set the OPENAI_API_KEY environment variable."
        )

    # Step 1: Retrieve relevant historical incidents
    results = get_relevant_incidents(incident, k=3)

    # Step 2: Prepare retrieved context
    context = "\n\n".join(
        f"""
Historical Incident {i + 1}
Problem: {doc.page_content}
Resolution: {doc.metadata.get("resolution", "Not documented")}
Category: {doc.metadata.get("category", "Unknown")}
Assignment Group: {doc.metadata.get("assignment_group", "Unknown")}
Urgency: {doc.metadata.get("urgency", "Unknown")}
Impact: {doc.metadata.get("impact", "Unknown")}
"""
        for i, doc in enumerate(results)
    )

    if not context:
        context = "No relevant historical incidents found."

    # Step 3: Initialize LLM
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=resolved_api_key
    )

    # Step 4: Connect prompt -> LLM -> output parser
    chain = prompt | llm | StrOutputParser()

    # Step 5: Invoke RAG chain
    return chain.invoke(
        {
            "incident": incident,
            "context": context
        }
    )


if __name__ == "__main__":

    ticket = input("Enter your IT incident: ")

    response = analyze_incident(ticket)

    print("\n--- AI INCIDENT ANALYSIS ---\n")
    print(response)
