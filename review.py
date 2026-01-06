import os
from google.cloud import storage
import vertexai
from vertexai.generative_models import GenerativeModel, Part

PROJECT_ID = "cp-sandbox-rohitvyankt-jagt029"
REGION = "us-central1" 
BUCKET_NAME = "dummy_hiring_project"
MAIN_FOLDER = "Hiring/" 

# Initialize Vertex AI
vertexai.init(project=PROJECT_ID, location=REGION)
model = GenerativeModel("gemini-2.0-flash")

def process_hiring_folders():
    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)
    
    blobs = bucket.list_blobs(prefix=MAIN_FOLDER)
    
    folders = {}
    for blob in blobs:
        parts = blob.name.split('/')
        if len(parts) > 2:
            folder_id = parts[1]
            if folder_id not in folders:
                folders[folder_id] = []
            folders[folder_id].append(blob)

    for folder_name, file_blobs in folders.items():
        print(f"--- Processing Candidate: {folder_name} ---")
        
        candidate_pdf = None
        policy_pdf = None

        for blob in file_blobs:
            if "candidate_data" in blob.name.lower():
                candidate_pdf = Part.from_uri(f"gs://{BUCKET_NAME}/{blob.name}", mime_type="application/pdf")
            elif "hiring_policy" in blob.name.lower():
                policy_pdf = Part.from_uri(f"gs://{BUCKET_NAME}/{blob.name}", mime_type="application/pdf")

        if candidate_pdf and policy_pdf:
            analyze_compliance(folder_name, candidate_pdf, policy_pdf)
        else:
            print(f"Missing required PDFs in folder: {folder_name}")

def analyze_compliance(candidate_name, candidate_doc, policy_doc):
    prompt = """ 
    I have provided two documents:
    1. A Candidate Information Form (Details of the applicant)
    2. A Hiring Policy Document (Criteria for employment)
    Task:
    - Compare the candidate's details against every policy requirement.
    - Identify if they satisfy all policies.
    - If they do NOT satisfy a policy, explicitly state which policy is failed and why.
    - Provide a final 'Hiring Recommendation' (Pass/Fail).

    Please format your response clearly with headers.
    """

    # Generate content using both PDFs as context
    response = model.generate_content([candidate_doc, policy_doc, prompt])
    
    print(response.text)
    print("-" * 50)

if __name__ == "__main__":
    process_hiring_folders()   