from fpdf import FPDF
import os

def generate_csr_report(data, output_path):
    pdf = FPDF()
    pdf.add_page()
    
    # Helper to get data
    def get(obj, path, default="N/A"):
        try:
            for part in path.split('.'):
                if isinstance(obj, dict): obj = obj.get(part, {})
                else: obj = getattr(obj, part, {})
            return obj if obj != {} else default
        except: return default

    # Border
    pdf.set_line_width(1)
    pdf.rect(5, 5, 200, 287)
    pdf.set_line_width(0.2)
    pdf.rect(7, 7, 196, 283)

    # Header
    pdf.set_font("Arial", "B", 24)
    pdf.set_text_color(30, 41, 59) # Slate 800
    pdf.cell(0, 20, "CSR Impact Audit Report", ln=True, align="C")
    
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(100, 116, 139) # Slate 500
    pdf.cell(0, 10, "Schedule VII Compliance Document | FY 2024-25", ln=True, align="C")
    pdf.ln(10)
    
    # Section: Company Info
    pdf.set_fill_color(241, 245, 249) # Slate 100
    pdf.rect(10, 50, 190, 25, 'F')
    pdf.set_xy(15, 55)
    
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(0, 0, 0)
    company_name = get(data, 'company_name') if isinstance(data, dict) else get(data, 'company_profile.user.name')
    cin = get(data, 'cin') if isinstance(data, dict) else get(data, 'company_profile.cin_number')
    
    pdf.cell(90, 8, f"Corporate Entity: {company_name}", ln=0)
    pdf.cell(90, 8, f"CIN: {cin}", ln=1)
    
    # Section: Project & NGO
    pdf.ln(15)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 10, "Project & Implementation Details", ln=True, border='B')
    pdf.ln(5)
    
    pdf.set_font("Arial", "", 11)
    project_title = get(data, 'project_title') if isinstance(data, dict) else get(data, 'project.title')
    ngo_name = get(data, 'ngo_name') if isinstance(data, dict) else get(data, 'project.ngo.user.name')
    location = get(data, 'location') if isinstance(data, dict) else get(data, 'project.location')
    category = get(data, 'category') if isinstance(data, dict) else get(data, 'project.category')
    
    # helper for label-value pair
    def add_row(label, value):
        pdf.set_font("Arial", "B", 11)
        pdf.cell(50, 10, label, ln=0)
        pdf.set_font("Arial", "", 11)
        pdf.cell(0, 10, str(value), ln=1)

    add_row("Project Title:", project_title)
    add_row("Implementing Agency:", ngo_name)
    add_row("Sector / Category:", f"{category} ({location})")
    
    # Financials
    pdf.ln(10)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Financial Disbursement Record", ln=True, border='B')
    pdf.ln(5)
    
    amount = get(data, 'amount')
    txn_id = get(data, 'txn_id') if isinstance(data, dict) else get(data, 'transaction_id')
    date_val = get(data, 'date') if isinstance(data, dict) else get(data, 'date').strftime('%Y-%m-%d')
    
    pdf.set_font("Arial", "", 12)
    pdf.cell(60, 12, "Disbursed Amount:", border=1)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 12, f" INR {amount:,.2f}", border=1, ln=True)
    
    pdf.set_font("Arial", "", 12)
    pdf.cell(60, 12, "Transaction Ref:", border=1)
    pdf.set_font("Courier", "", 12)
    pdf.cell(0, 12, f" {txn_id}", border=1, ln=True)
    
    pdf.set_font("Arial", "", 12)
    pdf.cell(60, 12, "Date of Transfer:", border=1)
    pdf.cell(0, 12, f" {date_val}", border=1, ln=True)
    
    # Certification
    pdf.ln(20)
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 6, "CERTIFICATION: This document certifies that the aforementioned funds have been successfully deployed for CSR activities compliant with the Companies Act, 2013. The implementing agency has verified the receipt and allocation of these funds for the stated project.")
    
    # Footer
    pdf.set_y(-40)
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 5, "System Generated Document | Verifiable via Resonant Perseverance Platform", ln=True, align="C")
    pdf.cell(0, 5, "Registered Office: Tech Hub, Lucknow, UP - 226010", ln=True, align="C")
    
    output_path = str(output_path) # Ensure string path
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    return output_path
