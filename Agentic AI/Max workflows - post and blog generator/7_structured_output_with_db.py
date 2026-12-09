# output is structured in this example, we are using structured output to extract data from PDF invoices and store it in a SQLite database. The workflow is as follows: 
# data must have certain shape and we want to make sure the output is structured and follows a certain schema
# both OpenAI and Ollama support structured output (they both offer structured output as a special output mode)

# this time we again accept user input, but with path to a file or folder that contains PDF invoices. The workflow will extract the text from the PDF invoices, and then use structured output to extract relevant data from the invoices (like vendor name, date, amount, tax, tax IDs etc.) and store it in a database.

# here we are getting JSON object with structured data out of PDF invoice files, and storing it in a SQLite database. The database schema is defined in the code below.

import json
import sys
import os
import sqlite3

# Run "uv sync" to install the below packages
from pypdf import PdfReader
from dotenv import load_dotenv
import requests

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Setup SQLite database and create a table for storing invoice data
# this db runs locally, no need for any cloud services, servers etc. SQLite is a lightweight database that is easy to set up and use for small-scale applications like this one. It will be stored in a file called invoices.db in the same directory as the script, as part of this project.
def setup_database():
    conn = sqlite3.connect("invoices.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY,
            vendor_name TEXT,
            vendor_address TEXT,
            vendor_tax_id TEXT,
            customer_name TEXT,
            customer_address TEXT,
            customer_tax_id TEXT,
            invoice_number TEXT,
            date TEXT,
            total_amount REAL,
            tax REAL
        )
    ''')
    conn.commit()
    return conn

# insert JSON object into the database
def insert_invoice_data(conn, invoice_data):
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO invoices (
            vendor_name, vendor_address, vendor_tax_id,
            customer_name, customer_address, customer_tax_id,
            invoice_number, "date", total_amount, tax
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        invoice_data.get("vendor", {}).get("name"),
        invoice_data.get("vendor", {}).get("address"),
        invoice_data.get("vendor", {}).get("taxId"),
        invoice_data.get("customer", {}).get("name"),
        invoice_data.get("customer", {}).get("address"),
        invoice_data.get("customer", {}).get("taxId"),
        invoice_data.get("invoiceNumber"),
        invoice_data.get("date"),
        invoice_data.get("totalAmount"),
        invoice_data.get("tax")
    ))
    conn.commit()

# not AI, just plain Python code to extract text from a PDF file
# we could upload  the PDF to OpenAI, but we would have to pay for the API call, so if we can avoid that, we should. The pypdf library is free and works well for extracting text from PDFs.
def get_pdf_content(pdf_path: str) -> str:
    with open(pdf_path, "rb") as f:
        reader = PdfReader(f)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
    return text


def extract_invoice_details(pdf_content: str) -> dict:
    if any(c in pdf_content for c in ('"""', "\\")):
        pdf_content = pdf_content.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    prompt = f"""
    You are an expert data extractor who excels at analyzing invoices.

    Extract all relevant data from the below invoice content (which was extracted from a PDF document).
    Make sure to capture data like vendor name, date, amount, tax, tax IDs etc.

    <invoice-content>
    {pdf_content}
    </invoice-content>

    Return your response as a JSON object without any extra text or explanation.
"""
    response = requests.post(
        "https://api.openai.com/v1/responses",
        json={
            "model": "gpt-4o-mini",
            "input": prompt,
            "text": {
                "format": {
                    "name": "invoice",
                    "type": "json_schema",
                    # altough we ask LLM to generate JSON, we still need to specify the schema to ensure the output is structured correctly according to our requirements.
                    "schema": {
                            "type": "object",
                            "properties": {
                                "vendor": {
                                    "type": "object",
                                    "properties": {
                                        "name": {
                                            "type": "string",
                                            # description is optional, but it helps the LLM understand what kind of data we expect in this field.
                                            "description": "The name of the vendor or company issuing the invoice."
                                        },
                                        "address": {
                                            "type": "string",
                                            "description": "The address of the vendor."
                                        },
                                        "taxId": {
                                            "type": "string",
                                            "description": "The tax identification number of the vendor."
                                        }
                                    },
                                    "additionalProperties": False,
                                    "required": ["name", "address", "taxId"]
                                },
                                "customer": {
                                    "type": "object",
                                    "properties": {
                                        "name": {
                                            "type": "string",
                                            "description": "The name of the customer or client."
                                        },
                                        "address": {
                                            "type": "string",
                                            "description": "The address of the customer."
                                        },
                                        "taxId": {
                                            "type": "string",
                                            "description": "The tax identification number of the customer."
                                        }
                                    },
                                    "additionalProperties": False,
                                    "required": ["name", "address", "taxId"]
                                },
                                "invoiceNumber": {
                                    "type": "string",
                                    "description": "The unique identifier for the invoice."
                                },
                                "date": {
                                    "type": "string",
                                    "description": "The date when the invoice was issued."
                                },
                                "totalAmount": {
                                    "type": "number",
                                    "description": "The total amount due on the invoice."
                                },
                                "tax": {
                                    "type": "number",
                                    "description": "The total tax amount applied to the invoice."
                                },
                            },
                        "additionalProperties": False,
                        "required": ["vendor", "customer", "invoiceNumber", "date", "totalAmount", "tax"],
                    },
                    "strict": True
                },
            }
        },
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}",
        }
    )

    response.raise_for_status()
    output = response.json().get("output", [])
    for item in output:
        if item.get("type") == "message":
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    return json.loads(content.get("text", "{}"))
    raise ValueError("No structured output text found in the API response.")


def main():
    # user input with path to a file or folder with PDFs
    if len(sys.argv) < 2:
        print("Usage: python main.py /path/to/file_or_folder")
        return

    path = sys.argv[1]
    pdf_files = []

    if not os.path.exists(path):
        print(f"Error: The path '{path}' does not exist.")
        return

    if os.path.isfile(path):
        if path.lower().endswith(".pdf"):
            pdf_files.append(path)
        else:
            print(f"Error: The file '{path}' is not a PDF file.")
            return
    elif os.path.isdir(path):
        for filename in os.listdir(path):
            if filename.lower().endswith(".pdf"):
                pdf_files.append(os.path.join(path, filename))

    if not pdf_files:
        print("No PDF files found.")
        return

    conn = setup_database()

    # Processes each PDF file
    for pdf_file in pdf_files:
        print(f"Processing {pdf_file}...")
        try:
            pdf_content = get_pdf_content(pdf_file)
            invoice_details = extract_invoice_details(pdf_content)
            # insterts JSON object with structured data into the SQLite database
            insert_invoice_data(conn, invoice_details)
            print("Extracted Invoice Details:")
            print(invoice_details)
            print("---------")
        except Exception as e:
            print(f"An error occurred while processing {pdf_file}: {e}")

    conn.close()


if __name__ == "__main__":
    main()