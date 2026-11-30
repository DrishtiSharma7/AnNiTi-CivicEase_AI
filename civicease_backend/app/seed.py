"""Seed scheme rule packs. ILLUSTRATIVE ONLY: a human reviewer must verify each rule against the
official source and set last_verified before these are shown as verified (see README)."""
from app.scholarship_catalog import SCHOLARSHIP_SCHEMES, build_scholarship_qa_entries

SCHEMES = [
    {
        "id": "pm-kisan", "pack": "Agricultural welfare", "name": "PM-KISAN (farmer income support)",
        "benefit": "Income support for farmer families, paid in instalments (verify current amount).",
        "state": "ALL", "deadline": None, "source_url": "https://pmkisan.gov.in/",
        "required_documents": ["aadhaar", "land_record"], "skill": "scheme-pm-kisan",
        "criteria": [
            {"id": "occupation", "label": "Occupation is farmer", "field": "occupation", "op": "==", "value": "FARMER"},
            {"id": "land", "label": "Owns cultivable land", "field": "land_holding_hectares", "op": ">", "value": 0},
        ],
    },
    {
        "id": "pm-jay", "pack": "Healthcare benefits", "name": "Ayushman Bharat PM-JAY (health cover)",
        "benefit": "Hospital cover for eligible families (verify current cover and eligibility list).",
        "state": "ALL", "deadline": None, "source_url": "https://pmjay.gov.in/",
        "required_documents": ["aadhaar", "income_certificate"], "skill": None,
        "criteria": [
            {"id": "income", "label": "Annual income up to Rs 2,50,000 (ILLUSTRATIVE)", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "post-matric-scholarship", "pack": "Scholarships", "name": "Post-matric scholarship",
        "benefit": "Tuition and maintenance support for eligible college, B.Tech, engineering, and diploma students via NSP (verify per state).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual income up to Rs 2,50,000 (ILLUSTRATIVE)", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "old-age-pension", "pack": "Central schemes", "name": "Old-age pension",
        "benefit": "Monthly pension for senior citizens (amount and rules vary by state).",
        "state": "ALL", "deadline": None, "source_url": "https://nsap.nic.in/",
        "required_documents": ["aadhaar", "income_certificate"], "skill": None,
        "criteria": [
            {"id": "age", "label": "Age 60 or above", "field": "age", "op": ">=", "value": 60},
            {"id": "income", "label": "Annual income up to Rs 1,00,000 (ILLUSTRATIVE)", "field": "annual_income", "op": "<=", "value": 100000},
        ],
    },
    {
        "id": "maternity-benefit", "pack": "Women and child welfare", "name": "Maternity benefit (illustrative)",
        "benefit": "Cash support for eligible women during pregnancy (verify current rules).",
        "state": "ALL", "deadline": None, "source_url": "https://wcd.nic.in/",
        "required_documents": ["aadhaar"], "skill": None,
        "criteria": [
            {"id": "gender", "label": "Woman applicant", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "age", "label": "Age 19 or above (ILLUSTRATIVE)", "field": "age", "op": ">=", "value": 19},
        ],
    },
    {
        "id": "skill-training", "pack": "Employment and skills", "name": "Skill training scheme (illustrative)",
        "benefit": "Short-term skill training with certification (verify current rules).",
        "state": "ALL", "deadline": None, "source_url": "https://www.msde.gov.in/",
        "required_documents": ["aadhaar"], "skill": None,
        "criteria": [
            {"id": "age", "label": "Age 15 or above (ILLUSTRATIVE)", "field": "age", "op": ">=", "value": 15},
            {"id": "age_max", "label": "Age 45 or below (ILLUSTRATIVE)", "field": "age", "op": "<=", "value": 45},
        ],
    },
    {
        "id": "pm-svanidhi", "pack": "Central schemes", "name": "PM SVANidhi (Street Vendor Micro-Credit)",
        "benefit": "Collateral-free working capital loan starting at Rs 10,000 for urban street vendors (myScheme / MoHUA).",
        "state": "ALL", "deadline": None, "source_url": "https://www.myscheme.gov.in/schemes/pm-svanidhi",
        "required_documents": ["aadhaar", "income_certificate"], "skill": None,
        "criteria": [
            {"id": "age", "label": "Age 18 or above", "field": "age", "op": ">=", "value": 18},
            {"id": "occupation", "label": "Self-employed or street vendor", "field": "occupation", "op": "in", "value": ["SELF_EMPLOYED", "DAILY_WAGE"]},
        ],
    },
    {
        "id": "aicte-pragati", "pack": "Scholarships", "name": "AICTE Pragati Scholarship for Girl Students",
        "benefit": "Rs 50,000 per annum towards tuition and academic expenses for girl students pursuing B.Tech, B.E., or technical diploma courses (AICTE).",
        "state": "ALL", "deadline": None, "source_url": "https://www.aicte-india.org/",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "gender", "label": "Female applicant", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
        ],
    },
    {
        "id": "ugc-pg-merit", "pack": "Scholarships", "name": "UGC Post-Graduate Merit Scholarship",
        "benefit": "Monthly fellowship for rank-holder students pursuing postgraduate courses (UGC / NSP).",
        "state": "ALL", "deadline": None, "source_url": "https://www.ugc.ac.in/",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "age_max", "label": "Age 30 or below", "field": "age", "op": "<=", "value": 30},
        ],
    },
    {
        "id": "umang-pmay-u", "pack": "Central schemes", "name": "Pradhan Mantri Awas Yojana - Urban (PMAY-U via UMANG)",
        "benefit": "Interest subsidy and housing assistance for EWS/LIG urban families (UMANG / myScheme).",
        "state": "ALL", "deadline": None, "source_url": "https://web.umang.gov.in/",
        "required_documents": ["aadhaar", "income_certificate"], "skill": None,
        "criteria": [
            {"id": "income", "label": "Annual family income up to Rs 3,00,000 (EWS)", "field": "annual_income", "op": "<=", "value": 300000},
        ],
    },
    {
        "id": "widow-pension-nsap", "pack": "Central schemes", "name": "Indira Gandhi National Widow Pension Scheme (Vidhwa Pension / IGNWPS)",
        "benefit": "Monthly pension for BPL widows aged 40-79 years under NSAP (https://nsap.nic.in/).",
        "state": "ALL", "deadline": None, "source_url": "https://nsap.nic.in/",
        "required_documents": ["aadhaar", "income_certificate"], "skill": None,
        "criteria": [
            {"id": "gender", "label": "Female applicant", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "age", "label": "Age 40 or above", "field": "age", "op": ">=", "value": 40},
        ],
    },
    {
        "id": "rajasthan-ekal-nari-pension", "pack": "State schemes", "name": "Rajasthan Mukhyamantri Ekal Nari Samman Pension (Vidhwa / Widow Pension)",
        "benefit": "Monthly pension for widow, divorced, or abandoned women domiciled in Rajasthan via Jan Soochna / SSP (https://rajasthan.gov.in).",
        "state": "RAJASTHAN", "deadline": None, "source_url": "https://rajasthan.gov.in",
        "required_documents": ["aadhaar", "income_certificate"], "skill": None,
        "criteria": [
            {"id": "state", "label": "Resident of Rajasthan", "field": "state", "op": "==", "value": "RAJASTHAN"},
            {"id": "gender", "label": "Female applicant", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "age", "label": "Age 18 or above", "field": "age", "op": ">=", "value": 18},
        ],
    },
]

PACKS = ["Central schemes", "State schemes", "Scholarships", "Healthcare benefits", "Agricultural welfare",
         "Women and child welfare", "Employment and skills"]

STATE_PORTALS = [
    {"state": "ANDHRA PRADESH", "type": "state", "scholarship_url": "https://ap.gov.in", "welfare_url": "https://ap.gov.in", "notes": "Navasakam Beneficiary Management"},
    {"state": "ARUNACHAL PRADESH", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://arunachal.gov.in", "notes": "Hosted on NSP"},
    {"state": "ASSAM", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://assam.gov.in", "notes": "Hosted on NSP"},
    {"state": "BIHAR", "type": "state", "scholarship_url": "https://bih.nic.in", "welfare_url": "https://bihar.gov.in", "notes": "RTPS"},
    {"state": "CHHATTISGARH", "type": "state", "scholarship_url": "https://cg.nic.in", "welfare_url": "https://cgstate.gov.in", "notes": ""},
    {"state": "GOA", "type": "state", "scholarship_url": "https://goa.gov.in", "welfare_url": "https://goaonline.gov.in", "notes": "Also on NSP"},
    {"state": "GUJARAT", "type": "state", "scholarship_url": "https://digitalgujarat.gov.in", "welfare_url": "https://gujarat.gov.in", "notes": ""},
    {"state": "HARYANA", "type": "state", "scholarship_url": "https://highereduhry.ac.in", "welfare_url": "https://saralharyana.gov.in", "notes": "Antyodaya-SARAL"},
    {"state": "HIMACHAL PRADESH", "type": "state", "scholarship_url": "https://cgg.gov.in", "welfare_url": "https://hp.gov.in", "notes": ""},
    {"state": "JHARKHAND", "type": "state", "scholarship_url": "https://cgg.gov.in", "welfare_url": "https://jharkhand.gov.in", "notes": ""},
    {"state": "KARNATAKA", "type": "state", "scholarship_url": "https://ssp.postmatric.karnataka.gov.in/", "welfare_url": "https://sevasindhu.karnataka.gov.in/", "notes": "Karnataka SSP & Seva Sindhu"},
    {"state": "KERALA", "type": "state", "scholarship_url": "https://kerala.gov.in", "welfare_url": "https://kerala.gov.in", "notes": ""},
    {"state": "MADHYA PRADESH", "type": "state", "scholarship_url": "https://mp.nic.in", "welfare_url": "https://samagra.gov.in", "notes": "Also mp.gov.in"},
    {"state": "MAHARASHTRA", "type": "state", "scholarship_url": "https://maharashtra.gov.in", "welfare_url": "https://mahaonline.gov.in", "notes": "MahaDBT / MahaOnline"},
    {"state": "MANIPUR", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://eservicesmanipur.gov.in", "notes": "Hosted on NSP"},
    {"state": "MEGHALAYA", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://megedistrict.gov.in", "notes": "Hosted on NSP"},
    {"state": "MIZORAM", "type": "state", "scholarship_url": "https://mizoram.gov.in", "welfare_url": "https://mizoram.gov.in", "notes": "Also on NSP"},
    {"state": "NAGALAND", "type": "state", "scholarship_url": "https://nagaland.gov.in", "welfare_url": "https://nagaland.gov.in", "notes": "Also on NSP"},
    {"state": "ODISHA", "type": "state", "scholarship_url": "https://odisha.gov.in", "welfare_url": "https://odisha.gov.in", "notes": "State Scholarship Portal / Prerana"},
    {"state": "PUNJAB", "type": "state", "scholarship_url": "https://punjab.gov.in", "welfare_url": "https://punjab.gov.in", "notes": "Dr. Ambedkar Portal"},
    {"state": "RAJASTHAN", "type": "state", "scholarship_url": "https://rajasthan.gov.in", "welfare_url": "https://rajasthan.gov.in", "notes": "Jan Soochna Portal"},
    {"state": "SIKKIM", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://sikkim.gov.in", "notes": "Hosted on NSP"},
    {"state": "TAMIL NADU", "type": "state", "scholarship_url": "https://tn.gov.in", "welfare_url": "https://tn.gov.in", "notes": ""},
    {"state": "TELANGANA", "type": "state", "scholarship_url": "https://cgg.gov.in", "welfare_url": "https://telangana.gov.in", "notes": ""},
    {"state": "TRIPURA", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://tripura.gov.in", "notes": "Hosted on NSP"},
    {"state": "UTTAR PRADESH", "type": "state", "scholarship_url": "https://up.gov.in", "welfare_url": "https://up.nic.in", "notes": "Also up.gov.in"},
    {"state": "UTTARAKHAND", "type": "state", "scholarship_url": "https://scholarships.gov.in/", "welfare_url": "https://uk.gov.in", "notes": "Hosted on NSP · Apuni Sarkar"},
    {"state": "WEST BENGAL", "type": "state", "scholarship_url": "https://oasis.gov.in", "welfare_url": "https://wb.gov.in", "notes": "Also wbhed.gov.in, wbmdfcscholarship.in"},
    {"state": "DELHI", "type": "ut", "scholarship_url": "https://delhigovt.nic.in", "welfare_url": "https://delhigovt.nic.in", "notes": "e-District Delhi & NSP"},
    {"state": "JAMMU & KASHMIR", "type": "ut", "scholarship_url": "https://jk.gov.in", "welfare_url": "https://jk.gov.in", "notes": "Also on NSP"},
    {"state": "LADAKH", "type": "ut", "scholarship_url": "https://ladakh.nic.in", "welfare_url": "https://ladakh.nic.in", "notes": "Also on NSP"},
    {"state": "CHANDIGARH", "type": "ut", "scholarship_url": "https://chdservices.gov.in", "welfare_url": "https://chdservices.gov.in", "notes": "Also on NSP"},
    {"state": "PUDUCHERRY", "type": "ut", "scholarship_url": "https://py.gov.in", "welfare_url": "https://py.gov.in", "notes": "Also on NSP"},
    {"state": "ANDAMAN & NICOBAR ISLANDS", "type": "ut", "scholarship_url": "https://andaman.gov.in", "welfare_url": "https://andaman.gov.in", "notes": "Also on NSP"},
    {"state": "DADRA & NAGAR HAVELI AND DAMAN & DIU", "type": "ut", "scholarship_url": "https://ddd.gov.in", "welfare_url": "https://ddd.gov.in", "notes": "Also on NSP"},
    {"state": "LAKSHADWEEP", "type": "ut", "scholarship_url": "https://lakshadweep.gov.in", "welfare_url": "https://lakshadweep.gov.in", "notes": "Also on NSP"},
]

for _sp in STATE_PORTALS:
    _slug = _sp["state"].lower().replace("&", "and").replace(" ", "-")
    SCHEMES.append({
        "id": f"state-welfare-{_slug}",
        "pack": "State schemes",
        "name": f"{_sp['state'].title()} State Scholarship & Welfare Services",
        "benefit": f"Official state scholarship ({_sp['scholarship_url']}) and citizen welfare portal ({_sp['welfare_url']})." + (f" {_sp['notes']}." if _sp["notes"] else ""),
        "state": _sp["state"],
        "deadline": None,
        "source_url": _sp["welfare_url"],
        "required_documents": ["aadhaar", "income_certificate"],
        "skill": None,
        "criteria": [
            {"id": "state", "label": f"Resident of {_sp['state'].title()}", "field": "state", "op": "==", "value": _sp["state"]},
        ],
    })

SCHEMES.extend(SCHOLARSHIP_SCHEMES)


TRAINED_QA_PAIRS = [
    {
        "prompt": "scheme for my btech scholership",
        "language": "en",
        "scheme_ids": ["aicte-pragati", "post-matric-scholarship", "ugc-pg-merit"],
        "solution": (
            "For a B.Tech / Engineering scholarship, here are your top official options (preliminary estimate):\n"
            "1. AICTE Pragati Scholarship (Rs 50,000/yr for girl students in AICTE-approved B.Tech/diploma courses; family income <= Rs 8,00,000) — https://www.aicte-india.org/\n"
            "2. Post-Matric Scholarship (Central & State tuition/maintenance support via National Scholarship Portal; income <= Rs 2,50,000) — https://scholarships.gov.in/\n"
            "3. State Scholarship Portals (e.g., MahaDBT, UP Scholarship, Karnataka SSP, Oasis WB) via /schemes.\n"
            "Required documents: Aadhaar, Income Certificate, and latest Marksheet. Next step: Ensure your profile marks you as a student, upload & audit your Income Certificate + Marksheet, then apply on NSP/AICTE."
        ),
    },
    {
        "prompt": "scheme for my btech scholership",
        "language": "hi",
        "scheme_ids": ["aicte-pragati", "post-matric-scholarship", "ugc-pg-merit"],
        "solution": (
            "बी.टेक / इंजीनियरिंग छात्रवृत्ति के लिए प्रमुख सरकारी योजनाएँ (प्रारंभिक अनुमान):\n"
            "1. AICTE प्रगति छात्रवृत्ति (तकनीकी डिप्लोमा/बी.टेक छात्राओं के लिए ₹50,000/वर्ष; पारिवारिक आय <= ₹8,00,000) — https://www.aicte-india.org/\n"
            "2. पोस्ट-मैट्रिक छात्रवृत्ति (नेशनल स्कॉलरशिप पोर्टल के माध्यम से; आय <= ₹2,50,000) — https://scholarships.gov.in/\n"
            "3. राज्य छात्रवृत्ति पोर्टल (MahaDBT, UP छात्रवृत्ति, कर्नाटक SSP आदि) — /schemes देखें।\n"
            "आवश्यक दस्तावेज़: आधार, आय प्रमाणपत्र और नवीनतम मार्कशीट। अगला कदम: दस्तावेज़ ऑडिट में अपने दस्तावेज़ जाँचें और आवेदन शुरू करें।"
        ),
    },
    {
        "prompt": "btech engineering scholarship eligibility and documents",
        "language": "en",
        "scheme_ids": ["aicte-pragati", "post-matric-scholarship"],
        "solution": (
            "B.Tech scholarship eligibility & documents (preliminary estimate):\n"
            "• AICTE Pragati: Female B.Tech/diploma student, family income <= Rs 8,00,000 (https://www.aicte-india.org/).\n"
            "• NSP Post-Matric: Enrolled college/B.Tech student, family income <= Rs 2,50,000 (https://scholarships.gov.in/).\n"
            "• Documents needed: Aadhaar, valid Income Certificate (not expired, name matching Aadhaar), and latest Marksheet."
        ),
    },
    {
        "prompt": "pm kisan farmer income support",
        "language": "en",
        "scheme_ids": ["pm-kisan"],
        "solution": (
            "PM-KISAN provides income support to landholding farmer families (https://pmkisan.gov.in/). "
            "Required documents: Aadhaar and Land Record (cultivable land > 0 hectares). Verify your documents in Document Audit before applying."
        ),
    },
    {
        "prompt": "health insurance scheme ayushman bharat",
        "language": "en",
        "scheme_ids": ["pm-jay"],
        "solution": (
            "Ayushman Bharat PM-JAY provides hospital cover for eligible families (https://pmjay.gov.in/). "
            "Required documents: Aadhaar and Income Certificate. Check your readiness report before submitting."
        ),
    },
    {
        "prompt": "street vendor loan pm svanidhi",
        "language": "en",
        "scheme_ids": ["pm-svanidhi"],
        "solution": (
            "PM SVANidhi offers collateral-free working capital loans starting at Rs 10,000 for urban street vendors aged 18+ "
            "(https://www.myscheme.gov.in/schemes/pm-svanidhi). Required documents: Aadhaar and Income Certificate."
        ),
    },
    {
        "prompt": "vidhwa ke liye schemes rajasthan me",
        "language": "hi",
        "scheme_ids": ["rajasthan-ekal-nari-pension", "widow-pension-nsap", "state-welfare-rajasthan"],
        "solution": (
            "राजस्थान में विधवा महिलाओं के लिए प्रमुख पेंशन व कल्याण योजनाएँ (प्रारंभिक अनुमान):\n"
            "1. राजस्थान मुख्यमंत्री एकल नारी सम्मान पेंशन योजना: राजस्थान की विधवा/परित्यक्ता महिलाओं के लिए मासिक पेंशन — https://rajasthan.gov.in (जन सूचना / SSP पोर्टल)\n"
            "2. इंदिरा गांधी राष्ट्रीय विधवा पेंशन योजना (IGNWPS): BPL विधवा महिलाओं (आयु 40+) के लिए केंद्रीय सहायता — https://nsap.nic.in/\n"
            "आवश्यक दस्तावेज़: आधार कार्ड, आय प्रमाणपत्र, पति का मृत्यु प्रमाणपत्र और जन आधार / निवास प्रमाणपत्र। अगला कदम: दस्तावेज़ ऑडिट में अपने दस्तावेज़ जाँचें और राजस्थान पोर्टल से आवेदन करें।"
        ),
    },
    {
        "prompt": "vidhwa ke liye schemes rajasthan me",
        "language": "en",
        "scheme_ids": ["rajasthan-ekal-nari-pension", "widow-pension-nsap", "state-welfare-rajasthan"],
        "solution": (
            "Top Widow (Vidhwa) Pension & Welfare Schemes in Rajasthan (preliminary estimate):\n"
            "1. Rajasthan Mukhyamantri Ekal Nari Samman Pension: Monthly pension for widows domiciled in Rajasthan — https://rajasthan.gov.in (Jan Soochna / SSP Portal)\n"
            "2. Indira Gandhi National Widow Pension Scheme (IGNWPS): Central monthly pension for BPL widows aged 40+ — https://nsap.nic.in/\n"
            "Required documents: Aadhaar, Income Certificate, husband's death certificate, and Rajasthan domicile/Jan Aadhaar. Next step: Verify your documents in Document Audit before applying."
        ),
    },
    {
        "prompt": "muje income certificate bnwana hai toh wo kese bnwau",
        "language": "hi",
        "scheme_ids": [],
        "solution": (
            "आय प्रमाणपत्र (Income Certificate) बनवाने की पूरी प्रक्रिया:\n"
            "1. ऑनलाइन / CSC केंद्र से आवेदन: अपने राज्य के e-District पोर्टल (जैसे UP: edistrict.up.gov.in, राजस्थान: emitra.rajasthan.gov.in, महाराष्ट्र: aaplesarkar.mahaonline.gov.in) पर लॉगिन करें या नज़दीकी CSC / ई-मित्र / तहसील केंद्र जाएँ।\n"
            "2. फॉर्म भरें: 'Income Certificate' सेवा चुनें, अपना नाम, पिता/पति का नाम, पता और परिवार की वार्षिक आय भरें (नाम बिल्कुल आधार कार्ड जैसा लिखें)।\n"
            "3. दस्तावेज़ अपलोड करें: आधार कार्ड, निवास प्रमाण (राशन कार्ड/बिजली बिल), स्व-घोषणा पत्र (Self-Declaration), और आय का प्रमाण (वेतन पर्ची/बैंक पासबुक/लेखपाल रिपोर्ट)।\n"
            "4. शुल्क व समय: ₹15-₹50 सरकारी शुल्क जमा करें। 7 से 15 कार्यदिवसों में तहसीलदार के डिजिटल हस्ताक्षर वाला प्रमाणपत्र डाउनलोड के लिए तैयार हो जाता है।"
        ),
    },
    {
        "prompt": "muje income certificate bnwana hai toh wo kese bnwau",
        "language": "en",
        "scheme_ids": [],
        "solution": (
            "How to apply for an Income Certificate:\n"
            "1. Apply via your State e-District Portal (e.g., UP: edistrict.up.gov.in, Rajasthan: emitra.rajasthan.gov.in, Maharashtra: aaplesarkar.mahaonline.gov.in) or visit your nearest CSC / Tehsil centre.\n"
            "2. Fill the Income Certificate form (ensure your name matches your Aadhaar spelling exactly).\n"
            "3. Upload required documents: Aadhaar Card, address proof (Ration Card/utility bill), Self-Declaration form, and income proof (salary slip/bank passbook/Patwari report).\n"
            "4. Pay the nominal state fee (Rs 15-50). Your digitally signed certificate is issued by the Tehsildar/SDM in 7-15 working days."
        ),
    },
    {
        "prompt": "konse document chaiye muje uske liye",
        "language": "hi",
        "scheme_ids": [],
        "solution": (
            "आय प्रमाणपत्र (Income Certificate) बनवाने के लिए आवश्यक दस्तावेज़:\n"
            "1. पहचान पत्र: आधार कार्ड (अनिवार्य; नाम की वर्तनी बिल्कुल सही होनी चाहिए)\n"
            "2. निवास प्रमाण: राशन कार्ड, बिजली/पानी का बिल, वोटर ID या किरायानामा\n"
            "3. स्व-घोषणा पत्र (Self-Declaration Form): आवेदक के हस्ताक्षर सहित\n"
            "4. आय का प्रमाण: वेतनभोगी हैं तो सैलरी स्लिप / Form-16; अन्य के लिए बैंक पासबुक स्टेटमेंट या ग्राम प्रधान/पार्षद/लेखपाल की आय रिपोर्ट\n"
            "5. पासपोर्ट साइज फोटो और सक्रिय मोबाइल नंबर (OTP सत्यापन हेतु)"
        ),
    },
    {
        "prompt": "konse document chaiye muje uske liye",
        "language": "en",
        "scheme_ids": [],
        "solution": (
            "Documents required for an Income Certificate:\n"
            "1. Identity Proof: Aadhaar Card (mandatory; ensure exact spelling match)\n"
            "2. Address Proof: Ration Card, electricity/water bill, Voter ID, or rent agreement\n"
            "3. Signed Self-Declaration Form\n"
            "4. Income Proof: Salary slip / Form-16 (if salaried), or bank passbook / Patwari / ward councillor income report\n"
            "5. Passport-size photograph & active mobile number for OTP"
        ),
    },
]
