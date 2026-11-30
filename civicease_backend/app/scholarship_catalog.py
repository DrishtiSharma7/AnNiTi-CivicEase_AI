"""Comprehensive 5-track Indian Scholarship Catalog (Girls, PwD, Merit/General, SC/ST/OBC/Minority, Special Welfare)."""

SCHOLARSHIP_SCHEMES = [
    # 1. Exclusively for Girls (Female Students)
    {
        "id": "ugc-indira-gandhi-single-girl", "pack": "Scholarships",
        "name": "UGC Indira Gandhi Single Girl Child Scholarship",
        "benefit": "Rs 36,200/year for 2 years for full-time non-professional PG (M.A., M.Sc., M.Com., MSW); age <= 30 at admission (All categories, no income cap).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "gender", "label": "Female applicant (Single Girl Child)", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "student", "label": "Currently a PG student", "field": "is_student", "op": "==", "value": True},
            {"id": "age", "label": "Age 30 or below at admission", "field": "age", "op": "<=", "value": 30},
        ],
    },
    {
        "id": "cbse-udaan-begum-hazrat-mahal", "pack": "Scholarships",
        "name": "CBSE Udaan / Begum Hazrat Mahal Girls Scholarship",
        "benefit": "Coaching support + Rs 6,000-12,000/year for Class 11-12 & minority girls transitioning to UG (income <= Rs 2,00,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "gender", "label": "Female student", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 2,00,000", "field": "annual_income", "op": "<=", "value": 200000},
        ],
    },
    {
        "id": "dst-wise-phd-pdf", "pack": "Scholarships",
        "name": "DST WISE-PhD / WISE-PDF STEM Fellowship",
        "benefit": "Rs 37,000-67,000/month fellowship + HRA + research contingency grant for women scientists/researchers in STEM (Ph.D. & Post-Doc).",
        "state": "ALL", "deadline": None, "source_url": "https://dst.gov.in/prize/wise-pdf-fellowship-results",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "gender", "label": "Woman researcher/student", "field": "gender", "op": "==", "value": "FEMALE"},
            {"id": "student", "label": "Enrolled in Ph.D. / Post-Doc STEM", "field": "is_student", "op": "==", "value": True},
        ],
    },

    # 2. Persons with Disabilities (PwD / Divyangjan - requires UDID >= 40%)
    {
        "id": "aicte-saksham", "pack": "Scholarships",
        "name": "AICTE Saksham Scholarship (Divyangjan / PwD)",
        "benefit": "Rs 50,000/year lump sum for tuition, books & assistive software for PwD students (UDID >= 40%) in AICTE Polytechnic Diploma / B.Tech / B.Pharm (income <= Rs 8,00,000).",
        "state": "ALL", "deadline": None, "source_url": "https://www.aicte.gov.in/index.php/schemes/students-development-schemes",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Enrolled in Diploma / Technical UG", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
        ],
    },
    {
        "id": "post-matric-pwd", "pack": "Scholarships",
        "name": "Post-Matric Scholarship for Students with Disabilities (DEPwD)",
        "benefit": "Full tuition reimbursement + Rs 750-1,600/month maintenance + disability allowance for Class 11-12, ITI, Diploma, UG & PG (UDID >= 40%, income <= Rs 2,50,000).",
        "state": "ALL", "deadline": None, "source_url": "https://www.myscheme.gov.in/schemes/post-dis",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 2,50,000", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "top-class-pwd", "pack": "Scholarships",
        "name": "Top Class Education for Students with Disabilities (DEPwD)",
        "benefit": "Tuition up to Rs 2,00,000/year + Rs 1,500-3,000/mo living + Rs 45,000 computer/assistive aid in IITs, IIMs, AIIMS, NLUs, NITs (UDID >= 40%, income <= Rs 6,00,000).",
        "state": "ALL", "deadline": None, "source_url": "https://depwd.gov.in/en/",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Enrolled in notified premier institute", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 6,00,000", "field": "annual_income", "op": "<=", "value": 600000},
        ],
    },
    {
        "id": "national-fellowship-pwd", "pack": "Scholarships",
        "name": "National Fellowship for PwD (NFPwD)",
        "benefit": "JRF (Rs 37,000/mo) & SRF (Rs 42,000/mo) + Rs 2,000/mo escort/reader allowance for M.Phil. & Ph.D. PwD scholars (UDID >= 40%, no income cap).",
        "state": "ALL", "deadline": None, "source_url": "https://depwd.gov.in/en/national-fellowship-for-pwd-2/",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Enrolled in M.Phil. / Ph.D.", "field": "is_student", "op": "==", "value": True},
        ],
    },
    {
        "id": "gyan-prabha-national-trust", "pack": "Scholarships",
        "name": "Gyan Prabha Scheme (National Trust PwD)",
        "benefit": "Financial aid for vocational courses, ITI, Diplomas & UG degrees for Autism, Cerebral Palsy, Intellectual & Multiple Disabilities (no income cap).",
        "state": "ALL", "deadline": None, "source_url": "https://depwd.gov.in/en/",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Enrolled in vocational/ITI/Diploma/UG", "field": "is_student", "op": "==", "value": True},
        ],
    },

    # 3. Open to Both Boys & Girls (Merit, EWS & General)
    {
        "id": "pm-usp-csss", "pack": "Scholarships",
        "name": "PM-USP Central Sector Scheme of Scholarship (CSSS)",
        "benefit": "Rs 12,000/yr (first 3 yrs UG) & Rs 20,000/yr (4th/5th yr UG & PG) for >80th percentile Class 12 students (B.A., B.Sc., B.Com., B.Tech, MBBS; income <= Rs 4.5-8L; 50:50 Boy:Girl split).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Regular UG/PG student (>80th percentile in 12th)", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 4,50,000 - 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
        ],
    },
    {
        "id": "pm-usp-jk-ladakh", "pack": "Scholarships",
        "name": "PM-USP Special Scholarship Scheme (J&K & Ladakh)",
        "benefit": "Full academic fee (up to Rs 3 Lakh for Medical) + Rs 1,00,000/year maintenance for J&K & Ladakh domicile students in UG, B.Tech, B.Pharm, MBBS/BDS (income <= Rs 8,00,000).",
        "state": "JAMMU & KASHMIR", "deadline": None, "source_url": "https://scholarships.gov.in/All-Scholarships",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "UG/Professional/Medical student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
            {"id": "state", "label": "Domicile of J&K or Ladakh", "field": "state", "op": "in", "value": ["JAMMU & KASHMIR", "LADAKH"]},
        ],
    },
    {
        "id": "delhi-higher-tech-support", "pack": "Scholarships",
        "name": "Delhi Higher & Technical Education Support Scheme",
        "benefit": "25% to 100% Tuition Fee Waiver (100% for NFSA/Ration Card holders) in Delhi State Universities (DTU, NSUT, IP Univ, AUD, DSEU) for Delhi Class 12 students (income <= Rs 2.5-6L).",
        "state": "DELHI", "deadline": None, "source_url": "https://higheredn.delhi.gov.in/higheredn/delhi-higher-technical-education-support-scheme",
        "required_documents": ["aadhaar", "income_certificate", "marksheet", "ration_card"], "skill": None,
        "criteria": [
            {"id": "state", "label": "Delhi resident (Class 12 from Delhi)", "field": "state", "op": "==", "value": "DELHI"},
            {"id": "student", "label": "Enrolled in Delhi State Univ Diploma/UG", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 6,00,000", "field": "annual_income", "op": "<=", "value": 600000},
        ],
    },
    {
        "id": "aicte-pg-ugc-net-jrf", "pack": "Scholarships",
        "name": "AICTE PG (GATE/GPAT) & UGC NET-JRF Fellowship",
        "benefit": "Rs 12,400/month (M.Tech/M.E./M.Arch/M.Pharm via GATE/GPAT) & Rs 37,000-42,000/month (Ph.D. via UGC/CSIR-NET JRF/SRF) for all boys & girls.",
        "state": "ALL", "deadline": None, "source_url": "https://www.aicte.gov.in/index.php/schemes/students-development-schemes",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "PG Technical / Ph.D. merit scholar", "field": "is_student", "op": "==", "value": True},
        ],
    },

    # 4. Category-Specific (SC, ST, OBC, EBC, DNT & Minorities)
    {
        "id": "pms-sc", "pack": "Scholarships",
        "name": "Post-Matric Scholarship for SC Students (PMS-SC)",
        "benefit": "100% non-refundable fees + academic allowance for SC students in ITI, Polytechnic Diploma, UG, PG & Ph.D. (income <= Rs 2,50,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/All-Scholarships",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is SC", "field": "category", "op": "==", "value": "SC"},
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 2,50,000", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "top-class-sc", "pack": "Scholarships",
        "name": "Top Class Education for SC Students",
        "benefit": "Full tuition + Rs 45,000 for laptop + Rs 3,000/month living allowance in notified premier institutions (IITs, IIMs, AIIMS, NLUs) for SC students (income <= Rs 8,00,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/All-Scholarships",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is SC", "field": "category", "op": "==", "value": "SC"},
            {"id": "student", "label": "UG/PG in notified premier institute", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
        ],
    },
    {
        "id": "nos-sc-abroad", "pack": "Scholarships",
        "name": "National Overseas Scholarship (NOS) for Master's & Ph.D. Abroad",
        "benefit": "Overseas tuition, visa, airfare & living allowance for Master's & Ph.D. abroad (SC, DNT, Landless Agricultural Labourers; income <= Rs 8,00,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/All-Scholarships",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is SC", "field": "category", "op": "==", "value": "SC"},
            {"id": "student", "label": "Master's / Ph.D. abroad candidate", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
        ],
    },
    {
        "id": "pms-st-umbrella", "pack": "Scholarships",
        "name": "Post-Matric Scholarship for ST & Umbrella Scheme",
        "benefit": "Tuition & maintenance support for ST students in all diplomas, UG & PG degrees (income <= Rs 2,50,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is ST", "field": "category", "op": "==", "value": "ST"},
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 2,50,000", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "st-top-class-fellowship", "pack": "Scholarships",
        "name": "National Fellowship & Top Class Scholarship for ST Students",
        "benefit": "Covers UG/PG in top-ranked institutes (income <= Rs 6,00,000) and M.Phil./Ph.D. fellowships for ST scholars.",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is ST", "field": "category", "op": "==", "value": "ST"},
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 6,00,000", "field": "annual_income", "op": "<=", "value": 600000},
        ],
    },
    {
        "id": "pm-yasasvi-obc-ebc-dnt", "pack": "Scholarships",
        "name": "PM YASASVI Post-Matric Scholarship (OBC / EBC / DNT)",
        "benefit": "Academic & maintenance allowance for OBC, EBC & DNT students in Class 11-12, Diploma, UG & PG degrees (income <= Rs 2,50,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is OBC/EWS", "field": "category", "op": "in", "value": ["OBC", "EWS"]},
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 2,50,000", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "dr-ambedkar-interest-subsidy", "pack": "Scholarships",
        "name": "Dr. Ambedkar Central Sector Interest Subsidy (OBC/EBC Abroad)",
        "benefit": "100% interest subsidy on education loans for OBC & EBC students pursuing Master's, M.Phil., or Ph.D. abroad.",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "caste_certificate", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "category", "label": "Category is OBC/EWS", "field": "category", "op": "in", "value": ["OBC", "EWS"]},
            {"id": "student", "label": "Master's/M.Phil./Ph.D. abroad student", "field": "is_student", "op": "==", "value": True},
        ],
    },
    {
        "id": "minority-mcm-scholarship", "pack": "Scholarships",
        "name": "Merit-cum-Means (MCM) Scholarship for Minorities",
        "benefit": "Rs 20,000-30,000/year for Muslim, Christian, Sikh, Buddhist, Jain & Parsi students in technical/professional UG/PG (B.Tech, MBBS, MBA, MCA; >=50% marks, income <= Rs 2,50,000).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Technical/Professional UG/PG student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 2,50,000", "field": "annual_income", "op": "<=", "value": 250000},
        ],
    },
    {
        "id": "manf-minority-phd", "pack": "Scholarships",
        "name": "Maulana Azad National Fellowship (MANF) for Minorities",
        "benefit": "Ph.D. research fellowship for Minority candidates (Muslim, Christian, Sikh, Buddhist, Jain, Parsi).",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Ph.D. research scholar", "field": "is_student", "op": "==", "value": True},
        ],
    },

    # 5. Special Welfare Categories (Orphans, Forces Wards & Workers)
    {
        "id": "aicte-swanath", "pack": "Scholarships",
        "name": "AICTE Swanath Scholarship (Orphans & Martyr Wards)",
        "benefit": "Rs 50,000/year for Orphans, COVID-19 parent loss, Armed Forces/CAPF martyr wards, or >=80% disabled parent wards in AICTE Diplomas & UG Degrees (income <= Rs 8,00,000).",
        "state": "ALL", "deadline": None, "source_url": "https://www.myscheme.gov.in/schemes/aicte-ssss",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Enrolled in AICTE Diploma/UG", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 8,00,000", "field": "annual_income", "op": "<=", "value": 800000},
        ],
    },
    {
        "id": "pmss-ex-servicemen", "pack": "Scholarships",
        "name": "Prime Minister's Scholarship Scheme (PMSS - Ex-Servicemen/CAPF/RPF)",
        "benefit": "Rs 3,000/month (Girls) & Rs 2,500/month (Boys) for wards/widows of Ex-Servicemen, CAPF, Assam Rifles & RPF pursuing B.Tech, MBBS, BDS, BBA, BCA, B.Pharm.",
        "state": "ALL", "deadline": None, "source_url": "https://scholarships.gov.in/",
        "required_documents": ["aadhaar", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Professional UG student (B.Tech/MBBS/BBA/BCA)", "field": "is_student", "op": "==", "value": True},
        ],
    },
    {
        "id": "beedi-cine-iomc-workers", "pack": "Scholarships",
        "name": "Financial Assistance to Wards of Beedi / Cine / IOMC / LSDM Workers",
        "benefit": "Scholarship for ITI, Polytechnic Diplomas & UG/PG degrees for registered unorganized worker families (income <= Rs 10,000/month) via NSP.",
        "state": "ALL", "deadline": None, "source_url": "https://www.myscheme.gov.in/schemes/faewbcilw-ppm",
        "required_documents": ["aadhaar", "income_certificate", "marksheet"], "skill": None,
        "criteria": [
            {"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True},
            {"id": "income", "label": "Annual family income up to Rs 1,20,000", "field": "annual_income", "op": "<=", "value": 120000},
        ],
    },
]


def build_scholarship_qa_entries() -> list[dict]:
    """Generate trained Q&A entries for all 5 scholarship tracks & NSP non-duplication rules."""
    entries = []
    for sc in SCHOLARSHIP_SCHEMES:
        docs = ", ".join(sc["required_documents"])
        sol_en = (
            f"{sc['name']}:\n"
            f"• Benefit & Rule: {sc['benefit']}\n"
            f"• Required Documents: {docs}\n"
            f"• Official Portal: {sc['source_url']}\n"
            "Note (NSP AY 2026-27 Non-Duplication Rule): You can hold at most one merit-based scheme alongside eligible welfare/fee-waiver schemes."
        )
        sol_hi = (
            f"{sc['name']}:\n"
            f"• लाभ व नियम: {sc['benefit']}\n"
            f"• आवश्यक दस्तावेज़: {docs}\n"
            f"• आधिकारिक पोर्टल: {sc['source_url']}\n"
            "नोट (NSP गैर-दोहराव नियम): आप एक समय में केवल एक मेरिट-आधारित छात्रवृत्ति (योग्य शुल्क-माफी के साथ) ले सकते हैं।"
        )
        entries.append({"prompt": sc["name"].lower(), "language": "en", "scheme_ids": [sc["id"]], "solution": sol_en})
        entries.append({"prompt": sc["name"].lower(), "language": "hi", "scheme_ids": [sc["id"]], "solution": sol_hi})

    # Track-level trained Q&As
    tracks = [
        ("scholarships for girls female students", "en",
         ["aicte-pragati", "ugc-indira-gandhi-single-girl", "cbse-udaan-begum-hazrat-mahal", "dst-wise-phd-pdf"],
         "Top Scholarships Exclusively for Girls (Female Students):\n"
         "1. AICTE Pragati (Diploma/B.Tech/B.Pharm, <= Rs 8L): Rs 50,000/yr — https://www.aicte.gov.in/index.php/schemes/students-development-schemes\n"
         "2. UGC Indira Gandhi Single Girl Child (PG, age <= 30, no income cap): Rs 36,200/yr — https://scholarships.gov.in/\n"
         "3. CBSE Udaan / Begum Hazrat Mahal (Class 11-12/Minority, <= Rs 2L): Rs 6,000-12,000/yr\n"
         "4. DST WISE-PhD/PDF (STEM Ph.D./Post-Doc): Rs 37,000-67,000/mo — https://dst.gov.in/prize/wise-pdf-fellowship-results"),
        ("scholarships for pwd divyangjan students", "en",
         ["aicte-saksham", "post-matric-pwd", "top-class-pwd", "national-fellowship-pwd", "gyan-prabha-national-trust"],
         "Scholarships for Persons with Disabilities (PwD / Divyangjan; requires Valid UDID Card >= 40%):\n"
         "1. AICTE Saksham (Diploma/B.Tech, <= Rs 8L): Rs 50,000/yr\n"
         "2. Post-Matric PwD (11-12/ITI/UG/PG, <= Rs 2.5L): Full tuition + maintenance\n"
         "3. Top Class PwD (IIT/IIM/AIIMS/NLU/NIT, <= Rs 6L): Up to Rs 2L tuition + Rs 45k aid\n"
         "4. NFPwD (M.Phil./Ph.D.): Rs 37k-42k/mo | 5. Gyan Prabha (National Trust): Vocational/UG"),
        ("scholarship schemes for boys and girls general ews merit", "en",
         ["pm-usp-csss", "pm-usp-jk-ladakh", "delhi-higher-tech-support", "aicte-pg-ugc-net-jrf"],
         "Merit, EWS & General Scholarships (Open to Both Boys & Girls):\n"
         "1. PM-USP CSSS (>80th percentile in 12th, <= Rs 4.5-8L): Rs 12,000-20,000/yr (50:50 split)\n"
         "2. PM-USP J&K/Ladakh (<= Rs 8L): Full fee + Rs 1L/yr maintenance\n"
         "3. Delhi Higher & Tech Support (DTU/NSUT/IPU/DSEU): 25%-100% fee waiver\n"
         "4. AICTE PG (GATE/GPAT: Rs 12,400/mo) & UGC NET-JRF (Rs 37k-42k/mo)"),
    ]
    for prompt, lang, sids, sol in tracks:
        entries.append({"prompt": prompt, "language": lang, "scheme_ids": sids, "solution": sol})
    return entries
