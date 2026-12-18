from agents.qualifier import extract_lead

message = """
Hello, we are looking for an AI chatbot for our company.
Our budget is around 2 lakh rupees.
We want to start within 30 days.
Please arrange a consultation.
"""

try:
    result = extract_lead(message=message, source="website")
    print("\nAI EXTRACTION RESULT")
    print(result.model_dump_json(indent=2))
except Exception as error:
    print("\nERROR:")
    print(error)
