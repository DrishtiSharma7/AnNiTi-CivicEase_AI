"""Comprehensive catalog of 8 categories of Indian civic, identity, welfare, revenue, transport, property, education & business documents."""
import re
from typing import Optional

# Each entry: (key, name, aliases, category, authority, portal, state_dependent, required_docs_en, required_docs_hi)
_RAW_DOCS = [
    # 1. Core Identity & Civil Registry
    ("aadhaar", "Aadhaar Card", ["aadhaar", "aadhar", "uidai", "आधार"], "Core Identity",
     "UIDAI", "https://myaadhaar.uidai.gov.in/", False,
     "Proof of Identity (PAN/Passport/Voter ID), Proof of Address (Utility Bill/Bank Passbook), Proof of Date of Birth (Birth Cert/10th Marksheet)",
     "पहचान प्रमाण (PAN/पासपोर्ट/वोटर ID), पता प्रमाण (बिजली बिल/बैंक पासबुक), जन्मतिथि प्रमाण (जन्म प्रमाणपत्र/10वीं मार्कशीट)"),
    ("pan_card", "PAN Card", ["pan card", "pan ", "permanent account number", "पैन कार्ड"], "Core Identity",
     "Income Tax Department (NSDL/UTIITSL)", "https://www.onlineservices.nsdl.com/", False,
     "Aadhaar Card (for e-KYC), 2 passport photos, Date of Birth proof (Aadhaar/10th Marksheet)",
     "आधार कार्ड (e-KYC हेतु), 2 पासपोर्ट फोटो, जन्मतिथि प्रमाण (आधार/10वीं मार्कशीट)"),
    ("voter_id", "Voter ID Card (EPIC)", ["voter id", "epic", "election", "वोटर"], "Core Identity",
     "Election Commission of India", "https://voters.eci.gov.in/", False,
     "Passport-size photo, Age proof (10th Marksheet/Birth Cert/Aadhaar), Address proof (Utility Bill/Ration Card/Aadhaar)",
     "पासपोर्ट फोटो, आयु प्रमाण (10वीं मार्कशीट/जन्म प्रमाणपत्र/आधार), पता प्रमाण (बिजली बिल/राशन कार्ड/आधार)"),
    ("passport", "Indian Passport", ["passport", "पासपोर्ट"], "Core Identity",
     "Ministry of External Affairs (Passport Seva)", "https://www.passportindia.gov.in/", False,
     "Aadhaar Card, PAN Card, Birth Certificate / 10th Marksheet, Current Address Proof (Bank Passbook/Utility Bill)",
     "आधार कार्ड, पैन कार्ड, जन्म प्रमाणपत्र / 10वीं मार्कशीट, वर्तमान पता प्रमाण (बैंक पासबुक/बिजली बिल)"),
    ("birth_certificate", "Birth Certificate", ["birth certificate", "janam praman", "जन्म प्रमाण"], "Core Identity",
     "Municipal Corporation / Gram Panchayat (CRS)", "https://dc.crsorgi.gov.in/", True,
     "Hospital discharge slip / birth record, Parents' Aadhaar Cards, Marriage Certificate (if available), Address proof",
     "अस्पताल की जन्म पर्ची, माता-पिता का आधार कार्ड, विवाह प्रमाणपत्र (यदि उपलब्ध हो), पता प्रमाण"),
    ("death_certificate", "Death Certificate", ["death certificate", "mrityu praman", "मृत्यु प्रमाण"], "Core Identity",
     "Municipal Corporation / Gram Panchayat (CRS)", "https://dc.crsorgi.gov.in/", True,
     "Hospital / Doctor death summary or cremation slip, Deceased person's Aadhaar, Applicant's ID proof, Address proof",
     "अस्पताल/डॉक्टर का मृत्यु विवरण या श्मशान पर्ची, मृतक का आधार कार्ड, आवेदक का पहचान पत्र, पता प्रमाण"),
    ("marriage_certificate", "Marriage Certificate", ["marriage certificate", "vivah praman", "विवाह प्रमाण"], "Core Identity",
     "SDM / Marriage Registrar", "State e-District Portal", True,
     "Bride & Groom Aadhaar/Age proof, Wedding invitation card, 2 wedding photos, 2 witnesses with Aadhaar/PAN",
     "वर-वधू का आधार व आयु प्रमाण, शादी का कार्ड, 2 विवाह फोटो, 2 गवाहों के आधार/पैन कार्ड"),
    ("domicile_certificate", "Domicile / Residence Certificate", ["domicile", "residence certificate", "niwas", "निवास प्रमाण"], "Core Identity",
     "State Revenue / SDM Office", "State e-District Portal", True,
     "Aadhaar Card, Ration Card / Utility Bill, 10th Marksheet / Birth Certificate, Self-declaration & Tehsildar/Patwari verification",
     "आधार कार्ड, राशन कार्ड / बिजली-पानी बिल, 10वीं मार्कशीट / जन्म प्रमाणपत्र, स्व-घोषणा व पटवारी/तहसीलदार सत्यापन"),

    # 2. Welfare, Subsidy & Social Security Cards
    ("ration_card", "Ration Card (AAY / PHH / Non-NFSA)", ["ration card", "ration", "aay", "phh", "nfsa", "राशन कार्ड"], "Welfare & Subsidy",
     "State Food & Civil Supplies Dept.", "https://nfsa.gov.in/", True,
     "Aadhaar Cards of all family members, Head of family (female) photo, Bank Passbook, Income Certificate, Address proof (Electricity/Gas bill), Surrender certificate (if transferring)",
     "परिवार के सभी सदस्यों के आधार कार्ड, परिवार की महिला मुखिया की फोटो, बैंक पासबुक, आय प्रमाणपत्र, पता प्रमाण (बिजली/गैस बिल)"),
    ("ayushman_card", "Ayushman Bharat Card (ABHA / PM-JAY)", ["ayushman", "abha", "pm-jay", "pmjay", "आयुष्मान"], "Welfare & Subsidy",
     "National Health Authority (NHA)", "https://beneficiary.nha.gov.in/", False,
     "Aadhaar Card (with mobile OTP), Ration Card / SECC family ID, Active mobile number",
     "आधार कार्ड (मोबाइल OTP हेतु), राशन कार्ड / परिवार ID, सक्रिय मोबाइल नंबर"),
    ("eshram_card", "e-Shram Card (UAN)", ["e-shram", "eshram", "ई-श्रम"], "Welfare & Subsidy",
     "Ministry of Labour & Employment", "https://eshram.gov.in/", False,
     "Aadhaar Card (linked to mobile), Bank Account Passbook (IFSC), Active mobile number",
     "आधार कार्ड (मोबाइल से लिंक), बैंक खाता पासबुक (IFSC सहित), सक्रिय मोबाइल नंबर"),
    ("labour_card", "Labour Card / Construction Worker ID", ["labour card", "labor card", "bocw", "mazdoor card", "मजदूर कार्ड", "श्रमिक"], "Welfare & Subsidy",
     "State BOCW Welfare Board", "State Labour / BOCW Portal", True,
     "Aadhaar Card, Bank Passbook, 90-day work certificate from contractor/union, Passport photo, Ration Card",
     "आधार कार्ड, बैंक पासबुक, ठेकेदार/यूनियन से 90 दिन कार्य प्रमाणपत्र, पासपोर्ट फोटो, राशन कार्ड"),
    ("udid_card", "UDID Card (Unique Disability ID)", ["udid", "disability", "divyang", "दिव्यांग"], "Welfare & Subsidy",
     "Dept. of Empowerment of Persons with Disabilities", "https://www.swavlambancard.gov.in/", False,
     "Aadhaar Card, Passport photo, Medical/Disability records or existing Disability Certificate, Address proof",
     "आधार कार्ड, पासपोर्ट फोटो, मेडिकल/दिव्यांगता रिपोर्ट या पुराना प्रमाणपत्र, पता प्रमाण"),
    ("senior_citizen_card", "Senior Citizen Card", ["senior citizen", "varishtha", "वरिष्ठ नागरिक"], "Welfare & Subsidy",
     "State Social Welfare Dept.", "State Citizen Portal", True,
     "Aadhaar Card / Age Proof (60+ years), Address Proof, 2 Passport photos, Blood group details",
     "आधार कार्ड / आयु प्रमाण (60+ वर्ष), पता प्रमाण, 2 पासपोर्ट फोटो, ब्लड ग्रुप विवरण"),
    ("bpl_card", "BPL Card (Below Poverty Line)", ["bpl", "below poverty", "बीपीएल"], "Welfare & Subsidy",
     "State Rural/Urban Development & Food Dept.", "State Citizen Portal", True,
     "Aadhaar Card, Income Certificate, Ration Card, Family register / Samagra / Parivar ID, Residence proof",
     "आधार कार्ड, आय प्रमाणपत्र, राशन कार्ड, परिवार रजिस्टर / फैमिली ID, निवास प्रमाण"),
    ("ppo_pension", "Pension Payment Order (PPO) / Pensioner ID", ["ppo", "pension payment order", "pensioner id", "पेंशनर"], "Welfare & Subsidy",
     "EPFO / State Treasury / CPAO", "https://www.epfindia.gov.in/", False,
     "Aadhaar Card, Bank Passbook, Service retirement/discharge order, UAN / Pension account details",
     "आधार कार्ड, बैंक पासबुक, सेवानिवृत्ति आदेश, UAN / पेंशन खाता विवरण"),

    # 3. Category, Income & Revenue Certificates
    ("income_certificate", "Income Certificate", ["income certificate", "cretificte", "cretificate", "aay praman", "आय प्रमाण"], "Revenue Certificates",
     "Tehsildar / SDM / Revenue Dept.", "State e-District Portal", True,
     "Aadhaar Card, Address proof (Ration Card / Electricity Bill), Signed Self-Declaration, Salary slip / Bank Passbook / Patwari report, Photo",
     "आधार कार्ड, पता प्रमाण (राशन कार्ड / बिजली बिल), स्व-घोषणा पत्र, सैलरी स्लिप / बैंक पासबुक / लेखपाल रिपोर्ट, फोटो"),
    ("caste_certificate", "Caste Certificate (SC / ST / OBC / SEBC)", ["caste certificate", "jati praman", "जाति प्रमाण", "sc certificate", "obc certificate"], "Revenue Certificates",
     "Tehsildar / SDM / Revenue Dept.", "State e-District Portal", True,
     "Aadhaar Card, Father/Family caste proof or land/revenue record, Ration Card / Address proof, Self-declaration, Photo",
     "आधार कार्ड, पिता/परिवार का जाति प्रमाण या राजस्व रिकॉर्ड, राशन कार्ड / पता प्रमाण, स्व-घोषणा पत्र, फोटो"),
    ("ews_certificate", "EWS Certificate (Income & Asset)", ["ews", "economically weaker", "ईडब्ल्यूएस"], "Revenue Certificates",
     "Tehsildar / SDM / District Magistrate", "State e-District Portal", True,
     "Aadhaar Card, Income Certificate (family income < Rs 8 Lakh), Land/Asset self-declaration, PAN Card, Ration Card, Photo",
     "आधार कार्ड, आय प्रमाणपत्र (पारिवारिक आय < ₹8 लाख), भूमि/संपत्ति स्व-घोषणा, पैन कार्ड, राशन कार्ड, फोटो"),
    ("ncl_certificate", "Non-Creamy Layer (NCL) Certificate", ["ncl", "non creamy", "non-creamy", "नॉन क्रीमी"], "Revenue Certificates",
     "Tehsildar / SDM", "State e-District Portal", True,
     "OBC Caste Certificate, Income Certificate / Last 3 years ITR or Salary slips, Aadhaar Card, Address proof",
     "OBC जाति प्रमाणपत्र, आय प्रमाणपत्र / पिछले 3 वर्षों का ITR या सैलरी स्लिप, आधार कार्ड, पता प्रमाण"),
    ("minority_certificate", "Minority Community Certificate", ["minority", "अल्पसंख्यक"], "Revenue Certificates",
     "SDM / District Minority Welfare Office", "State e-District Portal", True,
     "Aadhaar Card, Self-declaration of minority religion, School TC / Birth Certificate, Address proof, Photo",
     "आधार कार्ड, अल्पसंख्यक धर्म का स्व-घोषणा पत्र, स्कूल TC / जन्म प्रमाणपत्र, पता प्रमाण, फोटो"),
    ("pcc_character", "Character / Police Clearance Certificate (PCC)", ["character certificate", "pcc", "police clearance", "चरित्र प्रमाण"], "Revenue Certificates",
     "State Police / District SP Office", "State Police Citizen Portal", True,
     "Aadhaar Card, Passport/Voter ID, Address proof, 2 Passport photos, Affidavit of no criminal record",
     "आधार कार्ड, पासपोर्ट/वोटर ID, पता प्रमाण, 2 पासपोर्ट फोटो, आपराधिक रिकॉर्ड न होने का शपथ पत्र"),
    ("solvent_certificate", "Solvent / Valuation Certificate (Haisiyat)", ["solvent", "valuation certificate", "haisiyat", "हैसियत"], "Revenue Certificates",
     "District Magistrate / Tehsildar", "State e-District Portal", True,
     "Property Registry / Khatauni, CA/Approved Valuer Valuation Report, Bank balance/FD proof, Aadhaar, PAN, ITR",
     "संपत्ति रजिस्ट्री / खतौनी, मूल्यांकन रिपोर्ट, बैंक बैलेंस/FD प्रमाण, आधार, पैन, ITR"),
    ("legal_heir", "Surviving Member / Legal Heir Certificate (Varis)", ["legal heir", "surviving member", "varis", "वारिस"], "Revenue Certificates",
     "SDM / District Magistrate / Tehsildar", "State e-District Portal", True,
     "Death Certificate of deceased, Aadhaar of all surviving family members, Ration Card, Self-declaration & 2 witness statements",
     "मृतक का मृत्यु प्रमाणपत्र, सभी जीवित सदस्यों का आधार कार्ड, राशन कार्ड, स्व-घोषणा व 2 गवाहों के बयान"),

    # 4. Transport & Vehicle Documents
    ("learners_license", "Learner's License (LL)", ["learner", "learners license", "लर्नर लाइसेंस"], "Transport & Vehicle",
     "RTO / Ministry of Road Transport", "https://parivahan.gov.in/", False,
     "Aadhaar Card, Age proof (10th Marksheet/Birth Cert), Address proof, Form 1/1A (Medical if 40+), Passport photos",
     "आधार कार्ड, आयु प्रमाण (10वीं मार्कशीट/जन्म प्रमाणपत्र), पता प्रमाण, फॉर्म 1/1A, पासपोर्ट फोटो"),
    ("driving_license", "Driving License (DL)", ["driving license", "dl ", "parivahan", "ड्राइविंग लाइसेंस"], "Transport & Vehicle",
     "RTO / Parivahan Sewa", "https://parivahan.gov.in/", False,
     "Valid Learner's License (held >= 30 days), Aadhaar Card, Address & Age proof, Form 2, Vehicle for driving test",
     "वैध लर्नर लाइसेंस (कम से कम 30 दिन पुराना), आधार कार्ड, पता व आयु प्रमाण, फॉर्म 2"),
    ("rc_vehicle", "Registration Certificate (RC)", ["registration certificate", "rc ", "vehicle rc", "आरसी"], "Transport & Vehicle",
     "RTO / Vahan", "https://vahan.parivahan.gov.in/", False,
     "Form 20, Sale Certificate (Form 21), Roadworthiness (Form 22), Vehicle Insurance, PUC, Aadhaar & Address proof, Invoice",
     "फॉर्म 20, सेल सर्टिफिकेट (फॉर्म 21), वाहन बीमा, PUC, आधार व पता प्रमाण, खरीद बिल"),
    ("puc_certificate", "Pollution Under Control (PUC) Certificate", ["puc", "pollution", "प्रदूषण"], "Transport & Vehicle",
     "Authorized Emission Testing Centre", "https://puc.parivahan.gov.in/", False,
     "Vehicle Registration Certificate (RC) and physical vehicle emission test at authorized centre",
     "वाहन की RC और अधिकृत केंद्र पर वाहन का उत्सर्जन परीक्षण"),
    ("motor_insurance", "Motor Vehicle Insurance Policy", ["motor", "vehicle insurance", "car insurance", "bike insurance", "वाहन बीमा"], "Transport & Vehicle",
     "IRDAI-licensed Insurers", "Insurer / Parivahan Portal", False,
     "Vehicle RC, Previous policy (for renewal), Driving License, Aadhaar/PAN of owner",
     "वाहन RC, पिछली पॉलिसी (नवीनीकरण हेतु), ड्राइविंग लाइसेंस, मालिक का आधार/पैन"),
    ("idp_permit", "International Driving Permit (IDP)", ["idp", "international driving", "अंतर्राष्ट्रीय ड्राइविंग"], "Transport & Vehicle",
     "RTO / Parivahan Sewa", "https://parivahan.gov.in/", False,
     "Valid Indian Driving License, Valid Indian Passport & Visa/Ticket, Form 4A, Form 1A (Medical), Passport photos",
     "वैध भारतीय ड्राइविंग लाइसेंस, वैध पासपोर्ट व वीज़ा/टिकट, फॉर्म 4A, फॉर्म 1A (मेडिकल), पासपोर्ट फोटो"),

    # 5. Address, Utility & Financial Proofs
    ("electricity_bill", "Electricity Bill", ["electricity bill", "bijli bill", "बिजली बिल"], "Utility & Financial",
     "State DISCOM", "State Electricity Portal", True,
     "Consumer/CA number, Registered mobile, Latest bill within 3 months (for address proof)",
     "उपभोक्ता/CA नंबर, पंजीकृत मोबाइल, पिछले 3 महीनों का नवीनतम बिल (पता प्रमाण हेतु)"),
    ("water_bill", "Water Bill", ["water bill", "jal board", "पानी बिल"], "Utility & Financial",
     "Municipal Water Board (e.g. DJB)", "Municipal Water Portal", True,
     "KNO / Consumer number and latest municipal water bill",
     "KNO / उपभोक्ता संख्या और नवीनतम नगर निगम पानी का बिल"),
    ("gas_connection", "Piped Gas (PNG) / LPG Connection Book", ["png", "lpg", "gas connection", "गैस कनेक्शन"], "Utility & Financial",
     "OMCs (IOCL/BPCL/HPCL) / City Gas", "https://mylpg.in/", False,
     "Aadhaar Card, Address proof, Bank Passbook (for subsidy), Passport photo",
     "आधार कार्ड, पता प्रमाण, बैंक पासबुक (सब्सिडी हेतु), पासपोर्ट फोटो"),
    ("telecom_bill", "Postpaid Mobile / Landline / Broadband Bill", ["postpaid", "broadband", "landline", "फोन बिल"], "Utility & Financial",
     "Telecom Operator", "Operator Portal", False,
     "Aadhaar/e-KYC for new connection; latest itemized bill with address for address proof",
     "नए कनेक्शन के लिए आधार/e-KYC; पता प्रमाण हेतु पते सहित नवीनतम बिल"),
    ("bank_passbook", "Bank Passbook / Account Statement", ["bank passbook", "bank statement", "बैंक पासबुक"], "Utility & Financial",
     "Scheduled Commercial / Gramin Bank", "Bank Branch / NetBanking", False,
     "Aadhaar Card, PAN Card, 2 Passport photos, Initial deposit (for new account); attested photo on passbook for KYC",
     "आधार कार्ड, पैन कार्ड, 2 पासपोर्ट फोटो; KYC के लिए पासबुक पर प्रमाणित फोटो"),
    ("post_office_passbook", "Post Office Savings Passbook", ["post office", "डाकघर पासबुक"], "Utility & Financial",
     "India Post", "https://www.indiapost.gov.in/", False,
     "Aadhaar Card, PAN Card, 2 Passport photos, Account opening form",
     "आधार कार्ड, पैन कार्ड, 2 पासपोर्ट फोटो, खाता खोलने का फॉर्म"),
    ("rent_agreement", "Registered Rent / Lease Agreement", ["rent agreement", "lease agreement", "किरायानामा"], "Utility & Financial",
     "Sub-Registrar / State e-Registration", "State Stamp & Registration Portal", True,
     "Landlord & Tenant Aadhaar/PAN, Ownership proof of property, 2 witnesses with ID, Stamp duty e-challan",
     "मकान मालिक व किरायेदार का आधार/पैन, संपत्ति का स्वामित्व प्रमाण, 2 गवाहों के ID, स्टाम्प ड्यूटी"),
    ("employer_id", "Employer / PSU / Govt Service ID Card", ["employer id", "psu id", "service id", "कर्मचारी"], "Utility & Financial",
     "Employing Department / PSU", "Department HR Portal", False,
     "Appointment letter, Aadhaar/PAN, Passport photo, HR verification",
     "नियुक्ति पत्र, आधार/पैन, पासपोर्ट फोटो, HR सत्यापन"),
    ("arms_license", "Arms License", ["arms license", "शस्त्र लाइसेंस"], "Utility & Financial",
     "District Magistrate / Police Commissioner", "https://ndal-alis.gov.in/", True,
     "Aadhaar, PAN, Address & Age proof, Medical/Mental fitness certificate, Police verification, Threat/reason justification, Photos",
     "आधार, पैन, पता व आयु प्रमाण, मेडिकल फिटनेस प्रमाणपत्र, पुलिस सत्यापन, फोटो"),

    # 6. Property & Land Records
    ("sale_deed", "Sale Deed / Conveyance Deed / Registry", ["sale deed", "conveyance", "registry", "रजिस्ट्री"], "Property & Land",
     "Sub-Registrar Office", "State IGRS / Registration Portal", True,
     "Buyer & Seller Aadhaar/PAN, Previous title deed, Encumbrance Certificate, Stamp duty receipt, 2 witnesses",
     "क्रेता व विक्रेता का आधार/पैन, पिछला स्वामित्व दस्तावेज़, भारमुक्त प्रमाणपत्र (EC), स्टाम्प ड्यूटी रसीद, 2 गवाह"),
    ("property_tax", "Property Tax / House Tax Receipt", ["property tax", "house tax", "गृह कर"], "Property & Land",
     "Municipal Corporation / Nagar Palika", "Municipal Tax Portal", True,
     "Property ID / PID number, Sale Deed / Allotment letter, Previous tax receipt",
     "प्रॉपर्टी ID / PID नंबर, रजिस्ट्री / आवंटन पत्र, पिछली कर रसीद"),
    ("mutation_certificate", "Mutation Certificate (Dakhil-Kharij / Intiqal)", ["mutation", "dakhil", "kharij", "intiqal", "दाखिल खारिज"], "Property & Land",
     "Tehsildar / Municipal Revenue Dept.", "State Bhulekh / Municipal Portal", True,
     "Registered Sale Deed / Death+Legal Heir Cert, Stamp duty receipt, Application with affidavit, Aadhaar",
     "पंजीकृत सेल डीड / मृत्यु व वारिस प्रमाणपत्र, स्टाम्प रसीद, शपथ पत्र सहित आवेदन, आधार"),
    ("land_record", "Khatauni / Jamabandi / RoR / 7/12 Extract", ["khatauni", "jamabandi", "ror", "7/12", "land record", "खतौनी", "जमाबंदी"], "Property & Land",
     "State Revenue / Bhulekh Dept.", "State Bhulekh Portal", True,
     "District, Tehsil, Village name, and Khata / Khasra / Survey number (downloadable online or via Patwari/CSC)",
     "जिला, तहसील, ग्राम का नाम और खाता / खसरा / सर्वे नंबर (ऑनलाइन भूलेख या CSC से प्राप्त करें)"),
    ("allotment_letter", "Housing Board Allotment Letter (DDA/HUDA/MHADA)", ["allotment letter", "dda", "huda", "mhada", "आवंटन पत्र"], "Property & Land",
     "State Housing Board / Development Authority", "Authority Portal", True,
     "Application/Registration receipt, Aadhaar, PAN, Income/Category certificate (for EWS/LIG), Payment challan",
     "आवेदन रसीद, आधार, पैन, आय/जाति प्रमाणपत्र (EWS/LIG हेतु), भुगतान चालान"),
    ("encumbrance_cert", "Encumbrance Certificate (EC)", ["encumbrance", "भारमुक्त"], "Property & Land",
     "Sub-Registrar Office", "State IGRS / Registration Portal", True,
     "Sale Deed / Property details (Survey/Plot no., boundaries), Aadhaar, Application form & fee",
     "सेल डीड / संपत्ति का विवरण (सर्वे/प्लॉट नंबर), आधार कार्ड, आवेदन पत्र व शुल्क"),

    # 7. Education & Employment Documents
    ("marksheet_10", "Class 10th Marksheet & Passing Certificate", ["10th", "matriculation", "sslc", "marksheet", "10वीं"], "Education & Employment",
     "CBSE / ICSE / State Board", "https://www.digilocker.gov.in/", False,
     "Board Roll Number, Year of passing, School code (fetchable digitally on DigiLocker or via school)",
     "बोर्ड रोल नंबर, उत्तीर्ण वर्ष, स्कूल कोड (DigiLocker या स्कूल से प्राप्त करें)"),
    ("marksheet_12", "Class 12th Marksheet & Passing Certificate", ["12th", "intermediate", "hsc", "12वीं"], "Education & Employment",
     "CBSE / ICSE / State Board", "https://www.digilocker.gov.in/", False,
     "Class 12 Roll Number, Year of passing, Admit card / DigiLocker Aadhaar link",
     "कक्षा 12 रोल नंबर, उत्तीर्ण वर्ष, एडमिट कार्ड / DigiLocker आधार लिंक"),
    ("degree_diploma", "University Degree / Diploma Certificate", ["degree", "diploma", "convocation", "डिग्री"], "Education & Employment",
     "Recognized University / Technical Board", "University Portal / DigiLocker (NAD)", False,
     "All semester marksheets, Provisional certificate, Enrollment/Roll number, Aadhaar/ID",
     "सभी सेमेस्टर की मार्कशीट, प्रोविजनल सर्टिफिकेट, एनरोलमेंट/रोल नंबर, आधार/ID"),
    ("transfer_certificate", "Transfer / School Leaving Certificate (TC / SLC)", ["transfer certificate", "slc", "tc ", "टीसी"], "Education & Employment",
     "Last Attended School / College", "School / College Admin Office", False,
     "Written application from parent/student, Fee clearance (No-Dues), Previous marksheet, Student ID",
     "अभिभावक/छात्र का लिखित आवेदन, शुल्क बेबाकी (No-Dues), पिछली मार्कशीट, छात्र ID"),
    ("bonafide_cert", "Bonafide Student Certificate", ["bonafide", "बोनाफाइड"], "Education & Employment",
     "School / College / University", "Institution Admin / ERP", False,
     "College/School ID Card, Fee receipt of current academic year, Written request/application",
     "कॉलेज/स्कूल ID कार्ड, वर्तमान शैक्षणिक वर्ष की फीस रसीद, लिखित आवेदन"),
    ("uan_epf", "UAN / EPF Passbook", ["uan", "epf", "pf passbook", "पीएफ"], "Education & Employment",
     "Employees' Provident Fund Organisation (EPFO)", "https://unifiedportal-mem.epfindia.gov.in/", False,
     "UAN Number (activated), Aadhaar & PAN linked to UAN, Bank account with IFSC, Registered mobile",
     "सक्रिय UAN नंबर, UAN से लिंक आधार व पैन, IFSC सहित बैंक खाता, पंजीकृत मोबाइल"),
    ("esic_card", "ESIC Card (e-Pehchan)", ["esic", "e-pehchan", "ईएसआईसी"], "Education & Employment",
     "Employees' State Insurance Corporation", "https://www.esic.gov.in/", False,
     "Employer registration, Aadhaar Card, Bank details, Family members' Aadhaar & photos",
     "नियोक्ता पंजीकरण, आधार कार्ड, बैंक विवरण, परिवार के सदस्यों के आधार व फोटो"),

    # 8. Business & Tax Registrations
    ("udyam_msme", "Udyam Registration Certificate (MSME)", ["udyam", "msme", "उद्यम"], "Business & Tax",
     "Ministry of MSME", "https://udyamregistration.gov.in/", False,
     "Aadhaar Card of proprietor/partner/director, PAN Card, GSTIN (if applicable), Bank account details, NIC business code",
     "प्रोप्राइटर/पार्टनर का आधार कार्ड, पैन कार्ड, GSTIN (यदि लागू हो), बैंक खाता विवरण"),
    ("gst_registration", "GST Registration Certificate", ["gst", "gstin", "जीएसटी"], "Business & Tax",
     "GST Council / CBIC", "https://www.gst.gov.in/", False,
     "PAN Card of business/applicant, Aadhaar Card, Business address proof (Rent Agreement + NOC / Electricity Bill), Bank statement/cancelled cheque, Photo",
     "व्यवसाय/आवेदक का पैन कार्ड, आधार कार्ड, व्यवसाय पता प्रमाण (किरायानामा+NOC / बिजली बिल), बैंक स्टेटमेंट/रद्द चेक, फोटो"),
    ("shop_act", "Shop & Establishment License (Gumasta)", ["shop", "establishment", "gumasta", "गुमास्ता"], "Business & Tax",
     "State Labour / Municipal Dept.", "State Labour Portal", True,
     "Aadhaar & PAN of owner, Shop photo with signboard, Rent agreement / Ownership proof, Employee count details",
     "मालिक का आधार व पैन, साइनबोर्ड सहित दुकान की फोटो, किरायानामा / स्वामित्व प्रमाण"),
    ("fssai_license", "FSSAI License / Food Registration", ["fssai", "food license", "एफएसएसएआई"], "Business & Tax",
     "Food Safety and Standards Authority of India", "https://foscos.fssai.gov.in/", False,
     "Aadhaar & PAN, Passport photo, Business premises proof (Rent Agreement/Utility Bill), Food category list, Form-B (for State/Central license)",
     "आधार व पैन, पासपोर्ट फोटो, दुकान/परिसर का पता प्रमाण, खाद्य श्रेणी सूची"),
    ("trade_license", "Trade License", ["trade license", "ट्रेड लाइसेंस"], "Business & Tax",
     "Municipal Corporation / Municipality", "Municipal Citizen Portal", True,
     "Aadhaar & PAN, Property tax receipt / Rent agreement + Landlord NOC, Site plan / shop photo, Incorporation/Partnership deed (if firm)",
     "आधार व पैन, प्रॉपर्टी टैक्स रसीद / किरायानामा + NOC, दुकान की फोटो"),
    ("incorporation_deed", "Certificate of Incorporation / Partnership Deed", ["incorporation", "partnership deed", "cin ", "निगमन"], "Business & Tax",
     "Ministry of Corporate Affairs (MCA) / Registrar of Firms", "https://www.mca.gov.in/", False,
     "All Directors/Partners PAN & Aadhaar, Digital Signature (DSC), DIN, Registered office proof (Utility Bill + NOC), MOA/AOA or Partnership Deed",
     "सभी डायरेक्टर/पार्टनर का पैन व आधार, DSC, पंजीकृत कार्यालय प्रमाण (बिजली बिल + NOC), MOA/AOA या पार्टनरशिप डीड"),
]

DOCUMENT_CATALOG = [
    {
        "key": k, "name": name, "aliases": aliases, "category": cat, "authority": auth,
        "portal": portal, "state_dependent": st_dep, "docs_en": d_en, "docs_hi": d_hi,
    }
    for k, name, aliases, cat, auth, portal, st_dep, d_en, d_hi in _RAW_DOCS
]


def find_document_topic(message: str) -> Optional[dict]:
    m = message.lower()
    best, best_len = None, 0
    for doc in DOCUMENT_CATALOG:
        for alias in doc["aliases"]:
            a = alias.strip()
            if not a:
                continue
            if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", m) and len(a) > best_len:
                best, best_len = doc, len(a)
    return best


def format_document_answer(doc: dict, lang: str, state_portal: Optional[dict] = None) -> str:
    portal = state_portal["welfare_url"] if (state_portal and doc["state_dependent"]) else doc["portal"]
    state_note = f" ({state_portal['state'].title()})" if state_portal else ""
    if lang == "hi":
        return (
            f"{doc['name']}{state_note} ({doc['category']}):\n"
            f"• जारीकर्ता प्राधिकरण: {doc['authority']}\n"
            f"• आवश्यक दस्तावेज़: {doc['docs_hi']}\n"
            f"• आधिकारिक पोर्टल / प्रक्रिया: {portal}\n"
            "अगला कदम: यदि आपके पास ये दस्तावेज़ हैं, तो नीचे 📎 (Upload) बटन से अपलोड करें — मैं तुरंत जाँचकर बताऊँगा कि वे सही हैं या कोई त्रुटि है।"
        )
    return (
        f"{doc['name']}{state_note} ({doc['category']}):\n"
        f"• Issuing Authority: {doc['authority']}\n"
        f"• Required Documents: {doc['docs_en']}\n"
        f"• Official Portal / Process: {portal}\n"
        "Next step: If you already have these documents, upload them using the 📎 Upload button below — I will check if they are correct or need fixes."
    )


def build_trained_qa_entries() -> list[dict]:
    """Generate English and Hindi trained Q&A entries for all 55+ documents."""
    entries = []
    for doc in DOCUMENT_CATALOG:
        low = doc["name"].lower()
        for lang in ("en", "hi"):
            ans = format_document_answer(doc, lang)
            entries.append({"prompt": f"apply for {low}", "language": lang, "scheme_ids": [], "solution": ans})
            entries.append({"prompt": f"documents required for {low}", "language": lang, "scheme_ids": [], "solution": ans})
    return entries
