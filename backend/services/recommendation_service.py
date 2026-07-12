"""
Legal Recommendation Engine: given a detected intent, suggests next steps,
required documents, relevant authority, and evidence to preserve. This is
intentionally a curated lookup table (not LLM-generated) so the guidance
given is consistent, reviewable, and doesn't hallucinate procedural advice.
"""

_RECOMMENDATIONS: dict[str, dict] = {
    "theft_property": {
        "documents": [
            "Proof of ownership/purchase of the stolen item (invoice, receipt)",
            "Any photos or serial numbers identifying the item",
            "CCTV footage if available",
        ],
        "next_steps": [
            "File a First Information Report (FIR) at the nearest police station "
            "as soon as possible.",
            "Preserve any evidence such as photos, receipts, or witness contact details.",
            "Note the exact time, date, and location of the incident before it's forgotten.",
        ],
        "authority": "Local police station (jurisdictional)",
    },
    "fraud_cheating": {
        "documents": [
            "Transaction records (bank statements, UPI/payment screenshots)",
            "Chat/email correspondence with the other party",
            "Any advertisement, listing, or promise made by the other party",
        ],
        "next_steps": [
            "File a complaint with the National Cyber Crime Reporting Portal "
            "(cybercrime.gov.in) if the fraud occurred online, or at the local police station.",
            "Preserve all digital evidence (screenshots, transaction IDs) immediately.",
            "Contact your bank promptly if money was transferred, to attempt a reversal/freeze.",
        ],
        "authority": "Local police / Cyber Crime Cell",
    },
    "salary_employment_dispute": {
        "documents": [
            "Employment contract / appointment letter",
            "Salary slips and bank statements showing non-payment",
            "Any termination or resignation communication",
        ],
        "next_steps": [
            "Send a formal written notice to your employer demanding payment.",
            "Consider approaching the labour commissioner's office in your jurisdiction.",
            "This is generally a civil/labour law matter rather than one covered by "
            "the BNS/BNSS/BSA; a labour law advocate would be best placed to advise.",
        ],
        "authority": "Labour Commissioner's Office",
    },
    "contract_query": {
        "documents": [
            "The full contract document (all pages, including annexures)",
            "Any correspondence relating to the clause in question",
        ],
        "next_steps": [
            "Use the Contract Analyzer (Phase 2 feature) to get a clause-by-clause breakdown.",
            "Have an advocate review any clause before signing or acting on it.",
        ],
        "authority": "N/A — civil/contractual matter",
    },
    "domestic_violence": {
        "documents": [
            "Any medical records of injuries",
            "Photos, messages, or witness statements documenting the abuse",
        ],
        "next_steps": [
            "Contact the Women's Helpline (181) or local police for immediate safety.",
            "File a complaint under the Protection of Women from Domestic Violence Act "
            "and/or relevant BNS provisions with the police or a Protection Officer.",
            "Preserve evidence of cruelty/harassment safely, ideally outside the shared residence.",
        ],
        "authority": "Local police / Protection Officer / Women's Helpline (181)",
    },
    "assault_injury": {
        "documents": [
            "Medical examination report / injury certificate",
            "Photos of injuries taken as soon as possible",
            "Witness names and contact details",
        ],
        "next_steps": [
            "Seek medical attention first and obtain a medico-legal certificate.",
            "File an FIR at the nearest police station.",
            "Preserve any CCTV footage or witness statements promptly.",
        ],
        "authority": "Local police station",
    },
    "cybercrime_online": {
        "documents": [
            "Screenshots of the offending content/messages with timestamps",
            "URLs, usernames, or account handles involved",
        ],
        "next_steps": [
            "Report immediately at the National Cyber Crime Reporting Portal (cybercrime.gov.in) "
            "or call the Cyber Crime Helpline (1930).",
            "Do not delete any evidence — preserve chats, screenshots, and emails.",
            "Report the content to the platform (Instagram/Facebook/WhatsApp etc.) as well.",
        ],
        "authority": "Cyber Crime Cell / National Cyber Crime Reporting Portal",
    },
    "tenant_landlord_dispute": {
        "documents": [
            "Rental agreement",
            "Rent payment receipts / bank transfer records",
            "Photos of the property condition",
        ],
        "next_steps": [
            "Send a written notice to your landlord documenting the dispute.",
            "This is typically a civil matter handled under state Rent Control laws "
            "rather than the BNS/BNSS/BSA — a property law advocate can advise on the "
            "correct forum in your state.",
        ],
        "authority": "Rent Control Authority / Civil Court (state-specific)",
    },
    "defamation": {
        "documents": [
            "Screenshots or recordings of the defamatory statement",
            "Evidence of harm caused (loss of business, social standing, etc.)",
        ],
        "next_steps": [
            "Preserve evidence of the statement and its publication/reach.",
            "Consider sending a legal notice through an advocate before filing a complaint.",
        ],
        "authority": "Local police / Civil Court (for damages)",
    },
    "general_legal_info": {
        "documents": [],
        "next_steps": [
            "Feel free to ask a more specific question, or describe a situation "
            "you're facing, for tailored guidance.",
        ],
        "authority": "N/A",
    },
    "other_unclear": {
        "documents": [],
        "next_steps": [
            "Could you describe what happened in a bit more detail? For example, "
            "who was involved, when it happened, and what you're hoping to do next.",
        ],
        "authority": "N/A",
    },
}

_DEFAULT = _RECOMMENDATIONS["general_legal_info"]


def build_recommendations(intent: str) -> dict:
    return _RECOMMENDATIONS.get(intent, _DEFAULT)
