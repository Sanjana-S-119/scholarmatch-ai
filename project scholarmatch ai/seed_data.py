"""Sample scholarship data for the prototype.

IMPORTANT: Eligibility rules, amounts and deadlines here are simplified SAMPLE
values so the platform can be demonstrated. Always verify on the official portal.
Deadlines are generated relative to the day the database is created.
"""

DOC_TYPES = [
    "Aadhaar Card", "Income Certificate", "Community Certificate",
    "Domicile Certificate", "Latest Marksheet", "Class 12 Marksheet",
    "Bank Passbook", "Passport Size Photo", "Bonafide / College ID", "Fee Receipt",
]

NSP = "https://scholarships.gov.in/"
B4S = "https://www.buddy4study.com/"

# name, provider, kind, levels, streams, min_pct, max_income, categories, gender,
# states, amount, deadline_in_days, url, portal, description, documents
SCHOLARSHIPS = [
    ("Post Matric Scholarship for SC Students", "Ministry of Social Justice & Empowerment", "Government",
     "diploma,ug,pg", "ALL", 0, 250000, "SC", "any", "ALL",
     "Course fee + maintenance allowance", 40, NSP, "National Scholarship Portal (NSP)",
     "Central scheme that supports Scheduled Caste students after Class 10 by covering fees and a monthly maintenance allowance.",
     "Aadhaar Card,Income Certificate,Community Certificate,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID,Fee Receipt"),
    ("Post Matric Scholarship for ST Students", "Ministry of Tribal Affairs", "Government",
     "diploma,ug,pg", "ALL", 0, 250000, "ST", "any", "ALL",
     "Course fee + maintenance allowance", 45, NSP, "National Scholarship Portal (NSP)",
     "Central scheme for Scheduled Tribe students pursuing post-matric courses.",
     "Aadhaar Card,Income Certificate,Community Certificate,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID,Fee Receipt"),
    ("Merit-cum-Means Scholarship for Minorities", "Ministry of Minority Affairs", "Government",
     "diploma,ug,pg", "engineering,medical,management,law", 50, 250000, "Minority", "any", "ALL",
     "Course fee + maintenance allowance", 28, NSP, "National Scholarship Portal (NSP)",
     "For minority-community students in professional and technical courses who have good marks and need financial support.",
     "Aadhaar Card,Income Certificate,Latest Marksheet,Class 12 Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID,Fee Receipt"),
    ("Pre-Matric Scholarship for Minorities", "Ministry of Minority Affairs", "Government",
     "school", "ALL", 50, 100000, "Minority", "any", "ALL",
     "Rs. 1,000 - 10,000 per year", 18, NSP, "National Scholarship Portal (NSP)",
     "Helps minority students in Class 1-10 continue their schooling.",
     "Aadhaar Card,Income Certificate,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID"),
    ("Central Sector Scholarship for College Students", "Department of Higher Education", "Government",
     "ug,pg", "ALL", 80, 450000, "ALL", "any", "ALL",
     "Rs. 12,000 - 20,000 per year", 35, NSP, "National Scholarship Portal (NSP)",
     "Merit-based support for students who scored high in Class 12 and come from families with limited income.",
     "Aadhaar Card,Income Certificate,Class 12 Marksheet,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID"),
    ("AICTE Pragati Scholarship for Girls", "AICTE", "Government",
     "diploma,ug", "engineering", 0, 800000, "ALL", "female", "ALL",
     "Rs. 50,000 per year", 55, NSP, "National Scholarship Portal (NSP)",
     "Supports girls studying technical education (diploma or degree engineering) with a yearly allowance.",
     "Aadhaar Card,Income Certificate,Class 12 Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID,Fee Receipt"),
    ("Indira Gandhi Scholarship for Single Girl Child", "UGC", "Government",
     "pg", "ALL", 0, 0, "ALL", "female", "ALL",
     "Rs. 36,200 per year", 70, NSP, "National Scholarship Portal (NSP)",
     "For the only girl child of a family who is pursuing a postgraduate course.",
     "Aadhaar Card,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID"),
    ("National Means-cum-Merit Scholarship (NMMS)", "Ministry of Education", "Government",
     "school", "ALL", 55, 350000, "ALL", "any", "ALL",
     "Rs. 12,000 per year", 22, NSP, "National Scholarship Portal (NSP)",
     "Helps talented students from low-income families continue studies in Classes 9 to 12.",
     "Aadhaar Card,Income Certificate,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID"),
    ("Moovalur Ramamirtham Pudhumai Penn Scheme", "Government of Tamil Nadu", "State",
     "diploma,ug", "ALL", 0, 0, "ALL", "female", "Tamil Nadu",
     "Rs. 1,000 per month", 60, "https://www.tn.gov.in/", "Tamil Nadu Government portal",
     "Monthly support for girls from Tamil Nadu government schools who go on to higher education. (Government-school study history must be confirmed on the portal.)",
     "Aadhaar Card,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID"),
    ("BC / MBC Post Matric Scholarship (Tamil Nadu)", "Government of Tamil Nadu", "State",
     "diploma,ug,pg", "ALL", 0, 250000, "OBC", "any", "Tamil Nadu",
     "Fee concession + allowance", 32, "https://www.tn.gov.in/", "Tamil Nadu Government portal",
     "State scheme supporting BC / MBC students in Tamil Nadu in higher education.",
     "Aadhaar Card,Income Certificate,Community Certificate,Domicile Certificate,Latest Marksheet,Bank Passbook,Bonafide / College ID"),
    ("Kotak Kanya Scholarship", "Kotak Mahindra Group", "Private",
     "ug", "engineering,medical,management,law", 75, 600000, "ALL", "female", "ALL",
     "Up to Rs. 1,50,000 per year", 48, B4S, "Buddy4Study / provider portal",
     "Private scholarship for meritorious girls from low-income families entering professional degree courses.",
     "Aadhaar Card,Income Certificate,Class 12 Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID,Fee Receipt"),
    ("HDFC Parivartan ECSS Scholarship", "HDFC Bank", "Private",
     "school,diploma,ug,pg", "ALL", 55, 250000, "ALL", "any", "ALL",
     "Rs. 15,000 - 75,000 per year", 26, B4S, "Buddy4Study / provider portal",
     "Emergency crisis support for students whose family finances have been hit hard, from school to postgraduate level.",
     "Aadhaar Card,Income Certificate,Latest Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID,Fee Receipt"),
    ("Reliance Foundation Undergraduate Scholarship", "Reliance Foundation", "Private",
     "ug", "ALL", 60, 1500000, "ALL", "any", "ALL",
     "Up to Rs. 2,00,000 over the course", 80, B4S, "Buddy4Study / provider portal",
     "Merit and need-based support for first-year undergraduate students from across India.",
     "Aadhaar Card,Income Certificate,Class 12 Marksheet,Bank Passbook,Passport Size Photo,Bonafide / College ID"),
]

def steps_for(portal):
    return [
        f"Open the official site: {portal}.",
        "Register / log in and read the scheme instructions carefully.",
        "Fill in your personal, education and bank details exactly as in your documents.",
        "Upload the documents from your checklist (PDF / JPG, within the size limit).",
        "Review everything, submit, and save the acknowledgement number.",
        "Keep your documents ready for institute / department verification.",
    ]
