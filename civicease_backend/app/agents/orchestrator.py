"""ADK-style orchestrator: routes a citizen request to a specialist agent via typed task objects.
The Google ADK runtime can replace route()/handle() later; the task/result contracts stay the same."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel

from app import doc_knowledge, eligibility, llm, profile_parse, qa_store, retrieval, telemetry, trust
from app.agents import discovery, notification
from app.config import get_settings
from app.models import Scheme
from app.seed import STATE_PORTALS


class AgentName(str, Enum):
    profile = "profile"
    discovery = "discovery"
    eligibility = "eligibility"
    doc_auditor = "doc_auditor"
    app_prep = "app_prep"
    browser_action = "browser_action"
    notification = "notification"


class AgentTask(BaseModel):
    agent: AgentName
    user_id: str
    language: str = "en"
    payload: dict = {}


class AgentResult(BaseModel):
    agent: AgentName
    status: str                       # ok | needs_consent | needs_info | handoff
    language: str = "en"              # language tag shown on the chat bubble
    data: dict = {}
    human_gate: Optional[int] = None  # 1..5 when a human decision is required next


_KEYWORDS = [
    (AgentName.doc_auditor, ("document", "upload", "certificate", "cretificate", "cretificte", "certificat", "aadhaar", "photo", "दस्तावेज", "प्रमाणपत्र")),
    (AgentName.app_prep, ("apply", "application", "form", "fill", "आवेदन")),
    (AgentName.notification, ("status", "deadline", "remind", "track", "स्थिति")),
    (AgentName.eligibility, ("eligible", "qualify", "can i get", "पात्र")),
]
_MSG = {
    "consent": {"en": "I need your permission to use a few profile details before matching schemes.",
                "hi": "योजनाएँ खोजने से पहले मुझे आपकी कुछ जानकारी इस्तेमाल करने की अनुमति चाहिए।"},
    "upload": {"en": "Upload a photo or PDF of your document. Document-use consent comes first.",
               "hi": "अपने दस्तावेज़ की फोटो या PDF अपलोड करें। पहले दस्तावेज़-उपयोग की अनुमति चाहिए।"},
    "apply": {"en": "Create an application for a scheme, then follow the readiness steps.",
              "hi": "किसी योजना के लिए आवेदन बनाएँ, फिर तैयारी के चरण पूरे करें।"},
}


def route(message: str) -> AgentName:
    m = message.lower()
    for agent, words in _KEYWORDS:
        if any(w in m for w in words):
            return agent
    return AgentName.discovery


_HOWTO_WORDS = (
    "kaise", "kese", "bnwana", "banwana", "banao", "banaye", "bnana", "banana",
    "konse", "kaunse", "kya document", "which doc", "what doc", "how to",
    "apply", "krna", "karna", "chahiye", "chaiye", "chiye", "required", "need",
)
_PENDING_CERT_CTX: dict[str, str] = {}

_STATE_ALIASES = {
    "up": "UTTAR PRADESH",
    "uttar pradesh": "UTTAR PRADESH",
    "mp": "MADHYA PRADESH",
    "madhya pradesh": "MADHYA PRADESH",
    "uk": "UTTARAKHAND",
    "uttarakhand": "UTTARAKHAND",
    "wb": "WEST BENGAL",
    "west bengal": "WEST BENGAL",
    "jk": "JAMMU & KASHMIR",
    "ap": "ANDHRA PRADESH",
    "hp": "HIMACHAL PRADESH",
    "tn": "TAMIL NADU",
}


def _find_state(message: str) -> Optional[dict]:
    m = message.lower()
    for p in STATE_PORTALS:
        if p["state"].lower() in m:
            return p
    for alias, full in _STATE_ALIASES.items():
        if f" {alias} " in f" {m} ":
            return next((p for p in STATE_PORTALS if p["state"] == full), None)
    return None


def _is_cert_request(message: str) -> bool:
    m = message.lower()
    return any(w in m for w in ("certificate", "cretificate", "cretificte", "certificat", "income", "caste", "domicile", "प्रमाणपत्र", "आय"))


def _is_upload_intent(message: str) -> bool:
    m = message.lower()
    return any(w in m for w in ("upload", "audit", "check my doc", "scan", "verify my doc", "अपलोड", "जांच"))


def _is_doc_howto(message: str) -> bool:
    m = message.lower()
    return any(w in m for w in _HOWTO_WORDS)


def _state_cert_answer(state_portal: dict, lang: str) -> str:
    st = state_portal["state"].title()
    portal = state_portal["welfare_url"]
    notes = f" ({state_portal['notes']})" if state_portal.get("notes") else ""
    if lang == "hi":
        return (
            f"{st} में आय प्रमाणपत्र (Income Certificate) बनवाने के लिए आवश्यक दस्तावेज़:\n"
            "1. आधार कार्ड (पहचान व पता — नाम की वर्तनी बिल्कुल सही हो)\n"
            "2. निवास / पता प्रमाण: राशन कार्ड, परिवार पहचान पत्र (PPP) / बिजली-पानी बिल या वोटर ID\n"
            "3. स्व-घोषणा पत्र (Self-Declaration Form) — आवेदक के हस्ताक्षर सहित\n"
            "4. आय का प्रमाण: सैलरी स्लिप / बैंक पासबुक / पटवारी या तहसीलदार की आय रिपोर्ट\n"
            "5. पासपोर्ट साइज फोटो और सक्रिय मोबाइल नंबर (OTP के लिए)\n\n"
            f"आधिकारिक पोर्टल ({st}{notes}): {portal}\n"
            "अब आप नीचे 📎 (Upload) बटन से अपने दस्तावेज़ अपलोड करें — मैं तुरंत जाँचकर बताऊँगा कि वे सही हैं या कोई सुधार चाहिए।"
        )
    return (
        f"Documents required to apply for an Income Certificate in {st}:\n"
        "1. Aadhaar Card (identity & address — ensure exact spelling)\n"
        "2. Address / Residence Proof: Ration Card, utility bill, Voter ID, or state family ID\n"
        "3. Signed Self-Declaration Form\n"
        "4. Income Proof: Salary slip, bank passbook, or Patwari / Tehsildar income report\n"
        "5. Passport-size photo & active mobile number for OTP\n\n"
        f"Official {st} Portal{notes}: {portal}\n"
        "Next step: Upload your documents using the 📎 Upload button below — I will check and tell you if they are correct or need fixes."
    )


def handle(db, user, profile: dict, has_profile_consent: bool, message: str, language: str) -> dict:
    s = get_settings()
    lang = "hi" if language.lower().startswith("hi") else "en"
    agent = route(message)
    telemetry.emit("model_routing", model="mock" if s.use_mock_llm else s.model_lite, task="intent_routing",
                   routed_to=agent.value, mock=s.use_mock_llm)
    task = AgentTask(agent=agent, user_id=user.id, language=language)
    R = lambda **kw: AgentResult(agent=kw.pop("agent", agent), language=lang, **kw)

    state_hit = _find_state(message)
    doc_topic = doc_knowledge.find_document_topic(message)
    if user.id in _PENDING_CERT_CTX and state_hit and not _is_upload_intent(message):
        pending_key = _PENDING_CERT_CTX.pop(user.id)
        pending_doc = next((d for d in doc_knowledge.DOCUMENT_CATALOG if d["key"] == pending_key), None)
        ans = (
            doc_knowledge.format_document_answer(pending_doc, lang, state_hit)
            if pending_doc
            else _state_cert_answer(state_hit, lang)
        )
        res = R(agent=AgentName.doc_auditor, status="ok", data={"message": ans, "from_trained_db": True})
    elif doc_topic and not _is_upload_intent(message):
        if doc_topic["state_dependent"] and not state_hit:
            _PENDING_CERT_CTX[user.id] = doc_topic["key"]
            base = doc_knowledge.format_document_answer(doc_topic, lang)
            ask_st = (
                "\n\nकृपया अपना राज्य (State) बताएं (जैसे: हरियाणा, राजस्थान, उत्तर प्रदेश, महाराष्ट्र) ताकि मैं आपके राज्य का सटीक पोर्टल दे सकूँ।"
                if lang == "hi"
                else "\n\nWhich state are you applying in? (e.g. Haryana, Rajasthan, UP, Maharashtra) — tell me your state for the exact portal link."
            )
            res = R(agent=AgentName.doc_auditor, status="needs_info", data={"message": base + ask_st, "from_trained_db": True})
        else:
            _PENDING_CERT_CTX.pop(user.id, None)
            res = R(
                agent=AgentName.doc_auditor,
                status="ok",
                data={"message": doc_knowledge.format_document_answer(doc_topic, lang, state_hit), "from_trained_db": True},
            )
    elif _is_cert_request(message) and not _is_upload_intent(message):
        if state_hit:
            _PENDING_CERT_CTX.pop(user.id, None)
            res = R(agent=AgentName.doc_auditor, status="ok", data={"message": _state_cert_answer(state_hit, lang)})
        else:
            _PENDING_CERT_CTX[user.id] = "income_certificate"
            ask_state = (
                "आय प्रमाणपत्र (Income Certificate) के लिए आवश्यक दस्तावेज़ आपके राज्य के पोर्टल पर निर्भर करते हैं (आमतौर पर आधार कार्ड, निवास प्रमाण, स्व-घोषणा पत्र, आय प्रमाण और फोटो चाहिए)।\n"
                "कृपया बताएं आप किस राज्य (State) में आवेदन कर रहे हैं? (जैसे: हरियाणा, राजस्थान, उत्तर प्रदेश, महाराष्ट्र) — फिर मैं उस राज्य के सटीक दस्तावेज़ और पोर्टल बताऊँगा, और आप उन्हें अपलोड करके यहीं जाँच भी कर सकते हैं।"
                if lang == "hi"
                else "Documents for an Income Certificate depend slightly on your state (usually Aadhaar, address proof, signed self-declaration, income proof, and a photo).\n"
                "Which state are you applying in? (e.g., Haryana, Rajasthan, Uttar Pradesh, Maharashtra) — I will tell you the exact documents and portal for your state, and then you can upload them here to verify if they are correct."
            )
            res = R(agent=AgentName.doc_auditor, status="needs_info", data={"message": ask_state})
    elif agent == AgentName.doc_auditor and _is_doc_howto(message):
        cached = qa_store.lookup_trained_qa(db, message, lang)
        if cached:
            telemetry.emit("qa_cache", hit=True, source=cached.source)
            res = R(status="ok", data={"message": cached.solution, "from_trained_db": True})
        else:
            solution = llm.answer_civic_howto(message, profile, language)
            qa_store.save_trained_qa(db, message, solution, [], lang, source="learned")
            res = R(status="ok", data={"message": solution, "from_trained_db": False})
    elif agent in (AgentName.discovery, AgentName.eligibility):
        if not has_profile_consent:
            telemetry.emit("human_gate", gate=1, state="waiting", reason="profile consent")
            res = R(status="needs_consent", human_gate=1, data={"message": _MSG["consent"][lang]})
        else:
            nxt = profile_parse.next_question(profile, language)
            cached = qa_store.lookup_trained_qa(db, message, lang)
            if cached:
                telemetry.emit("qa_cache", hit=True, source=cached.source)
                matched = [db.get(Scheme, sid) for sid in (cached.scheme_ids or [])]
                matched = [s for s in matched if s is not None]
                cards = [discovery.card(s, eligibility.evaluate(s.criteria, profile), language) for s in matched]
                data = trust.guard({"message": cached.solution, "schemes": cards, "from_trained_db": True}, "scheme_match")
                res = R(status="ok", data=data)
            elif not profile and nxt:  # nothing known yet: the Profile agent asks the first simple question
                res = R(agent=AgentName.profile, status="needs_info", data={"next_question": nxt})
            else:
                hits = retrieval.search(db, message, k=5)
                matched = [s for s, _ in hits]
                if matched:
                    cards = [discovery.card(s, eligibility.evaluate(s.criteria, profile), language) for s in matched]
                    raw_data = {"schemes": cards}
                else:
                    raw_data = discovery.run(db, profile, language)
                    matched = [db.get(Scheme, c["scheme_id"]) for c in raw_data.get("schemes", [])[:4]]
                    matched = [s for s in matched if s is not None]
                solution = llm.answer_query(message, matched, profile, language)
                raw_data["message"] = solution
                raw_data["from_trained_db"] = False
                if matched:
                    qa_store.save_trained_qa(db, message, solution, [s.id for s in matched], lang, source="learned")
                data = trust.guard(raw_data, "scheme_match")
                if nxt and "schemes" in data:
                    data["next_question"] = nxt  # keep asking: unknown criteria become known
                res = R(status="ok", data=data)
    elif agent == AgentName.notification:
        res = R(status="ok", data=notification.run(db, user.id))
    elif agent == AgentName.doc_auditor:
        res = R(status="ok", human_gate=2, data={"message": _MSG["upload"][lang], "endpoint": "POST /documents"})
    else:
        res = R(status="ok", data={"message": _MSG["apply"][lang], "endpoint": "POST /applications"})
    return {"task": task.model_dump(mode="json"), "result": res.model_dump(mode="json")}
