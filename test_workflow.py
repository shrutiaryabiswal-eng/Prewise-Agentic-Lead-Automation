
from agents.workflow import process_lead


message = """
Hello, I am the founder of ABC Technologies.
We need an AI chatbot for customer support.
Our budget is around 2 lakh rupees.
We want to start within 30 days.
Please arrange a consultation.
"""

try:
    result = process_lead(
        message=message,
        source="website",
        contact_available=True
    )

    print("\n========== PREWISE LEADFLOW RESULT ==========")

    print("\nFINAL STATE:")
    print(result["final_state"])

    print("\nQUALIFICATION:")
    print(result["qualification"])

    print("\nROUTING:")
    print(result["routing"])

    print("\nPROCESSING TIME:")
    print(result["processing_time_ms"], "ms")

except Exception as error:
    print("WORKFLOW ERROR:", error)
