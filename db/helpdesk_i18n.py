"""Multilingual localization & keyword intent definitions for the AI Voting Help Desk.

Supported languages:
- en: English
- hi: Hindi (हिन्दी)
- bn: Bengali (বাংলা)
- te: Telugu (తెలుగు)
- ta: Tamil (தமிழ்)
- mr: Marathi (मराठी)
"""

from __future__ import annotations

from typing import Any

SUPPORTED_HELPDESK_LANGS = ("en", "hi", "bn", "te", "ta", "mr")

INTENT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "double_vote": (
        "double vote",
        "double-vote",
        "nullifier",
        "already been spent",
        "unrecognized anonymous",
        "ballot rejected",
        "दोबारा वोट",
        "दोहरे मतदान",
        "नलिफायर",
        "मतपत्र अस्वीकृत",
        "ডাবল ভোট",
        "পুনরায় ভোট",
        "ব্যালট বাতিল",
        "డబుల్ ఓటు",
        "రెండోసారి ఓటు",
        "నల్లిఫయర్",
        "బ్యాలెట్ తిరస్కరణ",
        "இரட்டை வாக்கு",
        "மீண்டும் வாக்களிக்க",
        "வாக்குச்சீட்டு நிராகரிப்பு",
        "दुबार मतदान",
        "दुहेरी मत",
        "मतपत्र नाकारले",
    ),
    "credential_duplicate": (
        "duplicate credential",
        "re-claim",
        "reclaim",
        "already voted",
        "already issued",
        "डुप्लीकेट क्रेडेंशियल",
        "पहले ही क्रेडेंशियल",
        "ডুপ্লিকেট ক্রেডেনশিয়াল",
        "ইতিমধ্যেই ভোট",
        "డూప్లికేట్ క్రెడెన్షియల్",
        "ఇప్పటికే ఓటు వేశారు",
        "நகல் சான்று",
        "ஏற்கனவே வாக்களித்த",
        "डुप्लिकेट क्रेडेंशियल",
        "आधीच मत दिले",
    ),
    "camera": (
        "camera",
        "webcam",
        "permission",
        "video",
        "liveness",
        "selfie",
        "face",
        "कैमरा",
        "वेबकैम",
        "लाइवनेस",
        "अनुमति",
        "चेहरा",
        "ক্যামেরা",
        "লাইভনেস",
        "অনুমতি",
        "ముఖం",
        "కెమెరా",
        "లైవ్‌నెస్",
        "అనుమతి",
        "கேமரா",
        "நேரலை",
        "அனுமதி",
        "मुग",
        "कॅमेरा",
        "लाईव्हनेस",
        "परवानगी",
    ),
    "accessibility": (
        "language",
        "hindi",
        "bengali",
        "telugu",
        "tamil",
        "marathi",
        "font",
        "size",
        "contrast",
        "readable",
        "dark",
        "light",
        "theme",
        "भाषा",
        "बड़ा",
        "फ़ॉन्ट",
        "ভাষা",
        "বড়",
        "ফন্ট",
        "భాష",
        "పెద్ద",
        "ఫాంట్",
        "மொழி",
        "எழுத்து",
        "பெரிய",
        "भाषा",
        "मोठा",
        "फॉन्ट",
    ),
    "salt": (
        "salt",
        "blinding",
        "mask",
        "digest",
        "सॉल्ट",
        "मास्क",
        "डाइजेस्ट",
        "সল্ট",
        "মাস্ক",
        "ডাইজেস্ট",
        "సాల్ట్",
        "మాస్క్",
        "டைஜெஸ்ட்",
        "உப்பு",
        "மறைப்பு",
        "सॉल्ट",
        "मास्किंग",
    ),
    "receipt": (
        "receipt",
        "verify my ballot",
        "explorer",
        "count",
        "commitment",
        "anonym",
        "privacy",
        "linked",
        "who i voted",
        "रसीद",
        "गोपनीयता",
        "गुमनाम",
        "রসিদ",
        "গোপনীয়তা",
        "যাচাই",
        "రసీదు",
        "గోప్యత",
        "అనామక",
        "ரசீது",
        "தனியுரிமை",
        "சரிபார்",
        "पावती",
        "गोपनीयता",
        "निनावी",
    ),
    "ocr": (
        "ocr",
        "scan",
        "upload",
        "document extract",
        "ओसीआर",
        "स्कैन",
        "अपलोड",
        "दस्तावेज़",
        "স্ক্যান",
        "আপলোড",
        "ওসিআর",
        "స్కాన్",
        "అప్‌లోడ్",
        "ఓసిఆర్",
        "ஸ்கேன்",
        "பதிவேற்ற",
        "ओसीआर",
        "स्कॅन",
        "अपलोड",
    ),
    "paused": (
        "paused",
        "pause",
        "suspended",
        "रुका",
        "रोका",
        "स्थगित",
        "বিরতি",
        "স্থগিত",
        "నిలిపివేత",
        "ఆపివేయబడింది",
        "இடைநிறுத்த",
        "थांबवले",
    ),
    "concluded": (
        "concluded",
        "ended",
        "closed",
        "over",
        "समाप्त",
        "बंद",
        "সমাপ্ত",
        "শেষ",
        "ముగిసింది",
        "మూసివేయ",
        "முடிவடைந்தது",
        "संपली",
        "बंद",
    ),
    "gps": (
        "gps",
        "geofence",
        "out of zone",
        "out-of-zone",
        "location",
        "spoof",
        "distance",
        "km",
        "जीपीएस",
        "जियोफेंस",
        "स्थान",
        "बाहर",
        "दूरी",
        "জিপিএস",
        "অবস্থান",
        "বাইরে",
        "దూరం",
        "స్థానం",
        "బయట",
        "ஜிபிஎஸ்",
        "இருப்பிடம்",
        "தூரம்",
        "जीपीएस",
        "ठिकाण",
        "अंतर",
    ),
    "not_found": (
        "not found",
        "unregistered",
        "missing id",
        "wrong id",
        "missing uniqueid",
        "wrong uniqueid",
        "uniqueid not found",
        "unique id not found",
        "नहीं मिला",
        "पंजीकृत नहीं",
        "পাওয়া যায়নি",
        "নিবন্ধিত নয়",
        "కనుగొనబడలేదు",
        "నమోదు కాలేదు",
        "காணப்படவில்லை",
        "பதிவு இல்லை",
        "सापडले नाही",
        "नोंदणी नाही",
    ),
    "ineligible": (
        "ineligible",
        "not eligible",
        "अपात्र",
        "অযোগ্য",
        "అనర్హ",
        "தகுதியற்ற",
        "अपात्र",
    ),
    "mismatch": (
        "mismatch",
        "dob",
        "birth",
        "name",
        "नाम",
        "जन्म",
        "मेल नहीं",
        "নাম",
        "জন্ম",
        "মিলছে না",
        "పేరు",
        "పుట్టిన తేదీ",
        "సరిపోలలేదు",
        "பெயர்",
        "பிறந்த தேதி",
        "பொருந்தவில்லை",
        "नाव",
        "जन्मतारीख",
        "जुळत नाही",
    ),
}

FIELD_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "ocr": "OCR Scan",
        "liveness": "Liveness Check",
        "gps": "GPS Validation",
        "full_name": "Full Legal Name",
        "dob": "Date of Birth",
        "docs_fallback": "documentation fields",
        "zone_fallback": "your registered constituency geofence",
    },
    "hi": {
        "ocr": "OCR स्कैन",
        "liveness": "लाइवनेस जांच",
        "gps": "GPS सत्यापन",
        "full_name": "पूरा कानूनी नाम",
        "dob": "जन्म तिथि",
        "docs_fallback": "दस्तावेज़ विवरण",
        "zone_fallback": "आपका अधिकृत निर्वाचन क्षेत्र जियोफेंस",
    },
    "bn": {
        "ocr": "OCR স্ক্যান",
        "liveness": "লাইভনেস পরীক্ষা",
        "gps": "GPS যাচাই",
        "full_name": "সম্পূর্ণ আইনি নাম",
        "dob": "জন্ম তারিখ",
        "docs_fallback": "নথির তথ্য",
        "zone_fallback": "আপনার অনুমোদিত নির্বাচনী জিওফেন্স",
    },
    "te": {
        "ocr": "OCR స్కాన్",
        "liveness": "లైవ్‌నెస్ తనిఖీ",
        "gps": "GPS ధృవీకరణ",
        "full_name": "పూర్తి న్యాయమైన పేరు",
        "dob": "పుట్టిన తేదీ",
        "docs_fallback": "పత్రాల వివరాలు",
        "zone_fallback": "మీ నమోదిత నియోజకవర్గ జియోఫెన్స్",
    },
    "ta": {
        "ocr": "OCR ஸ்கேன்",
        "liveness": "நேரலை சோதனை",
        "gps": "GPS சரிபார்ப்பு",
        "full_name": "முழு சட்டப்பூர்வ பெயர்",
        "dob": "பிறந்த தேதி",
        "docs_fallback": "ஆவண விவரங்கள்",
        "zone_fallback": "உங்கள் பதிவு செய்யப்பட்ட தொகுதி ஜியோஃபென்ஸ்",
    },
    "mr": {
        "ocr": "OCR स्कॅन",
        "liveness": "लाईव्हनेस तपासणी",
        "gps": "GPS पडताळणी",
        "full_name": "पूर्ण कायदेशीर नाव",
        "dob": "जन्मतारीख",
        "docs_fallback": "दस्तऐवज माहिती",
        "zone_fallback": "तुमचे अधिकृत मतदारसंघ जिओफेन्स",
    },
}

ACTION_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "run_diagnostics": "Re-Check Status",
        "fix_voter_id_format": "Fix ID to {hint}",
        "sync_profile_fields": "Sync MongoDB Name & DOB + OCR",
        "run_missing_checks": "Auto-Run Missing Checks",
        "use_sandbox_liveness": "Use Sandbox Liveness Check",
        "recalibrate_gps": "Recalibrate GPS to Authorized Zone",
        "verify_and_proceed": "Verify Eligibility & Continue",
        "regenerate_salt": "Regenerate Blinding Salt",
        "jump_to_step3": "Go to Masked Ballot",
        "switch_eligible_profile": "Load Eligible Unvoted Profile",
        "reset_voter_session": "Start Fresh Session",
        "verify_receipt_explorer": "Inspect / Verify Receipt",
        "view_seat_results": "View Live Seat Margins",
        "enable_readable_mode": "Enable Large / Crisp Mode",
        "open_customizer_text": "Open UI & Text Studio",
    },
    "hi": {
        "run_diagnostics": "स्थिति पुनः जांचें",
        "fix_voter_id_format": "आईडी को {hint} में सुधारें",
        "sync_profile_fields": "MongoDB नाम/जन्मतिथि मिलाएं + OCR",
        "run_missing_checks": "लंबित जांच स्वतः पूरी करें",
        "use_sandbox_liveness": "सैंडबॉक्स लाइवनेस जांच उपयोग करें",
        "recalibrate_gps": "अधिकृत क्षेत्र में GPS री-कैलिब्रेट करें",
        "verify_and_proceed": "पात्रता सत्यापित करें और आगे बढ़ें",
        "regenerate_salt": "नया ब्लाइंडिंग सॉल्ट बनाएं",
        "jump_to_step3": "मास्क्ड मतपत्र पर जाएं",
        "switch_eligible_profile": "पात्र अनवोटेड प्रोफ़ाइल लोड करें",
        "reset_voter_session": "नया मतदान सत्र शुरू करें",
        "verify_receipt_explorer": "रसीद की जांच करें",
        "view_seat_results": "लाइव सीट परिणाम देखें",
        "enable_readable_mode": "बड़ा और स्पष्ट मोड चालू करें",
        "open_customizer_text": "UI और टेक्स्ट स्टूडियो खोलें",
    },
    "bn": {
        "run_diagnostics": "অবস্থা পুনরায় পরীক্ষা করুন",
        "fix_voter_id_format": "আইডি {hint}-এ ঠিক করুন",
        "sync_profile_fields": "MongoDB নাম ও জন্মতারিখ মেলান + OCR",
        "run_missing_checks": "বাকি পরীক্ষা স্বয়ংক্রিয়ভাবে চালান",
        "use_sandbox_liveness": "স্যান্ডবক্স লাইভনেস পরীক্ষা চালান",
        "recalibrate_gps": "অনুমোদিত এলাকায় GPS রিক্যালিব্রেট করুন",
        "verify_and_proceed": "যোগ্যতা যাচাই করে এগিয়ে যান",
        "regenerate_salt": "নতুন ব্লাইন্ডিং সল্ট তৈরি করুন",
        "jump_to_step3": "মাস্কড ব্যালটে যান",
        "switch_eligible_profile": "যোগ্য অব্যবহৃত প্রোফাইল লোড করুন",
        "reset_voter_session": "নতুন সেশন শুরু করুন",
        "verify_receipt_explorer": "এক্সপ্লোরারে রসিদ যাচাই করুন",
        "view_seat_results": "লাইভ আসনের ব্যবধান দেখুন",
        "enable_readable_mode": "বড় ও স্পষ্ট মোড চালু করুন",
        "open_customizer_text": "UI ও টেক্সট স্টুডিও খুলুন",
    },
    "te": {
        "run_diagnostics": "స్థితిని మళ్ళీ తనిఖీ చేయండి",
        "fix_voter_id_format": "IDని {hint}గా సరిదిద్దండి",
        "sync_profile_fields": "MongoDB పేరు/తేదీ సమకాలీకరించు + OCR",
        "run_missing_checks": "మిగిలిన తనిఖీలు స్వయంచాలకంగా చేయండి",
        "use_sandbox_liveness": "శాండ్‌బాక్స్ లైవ్‌నెస్ ఉపయోగించండి",
        "recalibrate_gps": "అధికృత ప్రాంతానికి GPS రీకాలిబ్రేట్ చేయండి",
        "verify_and_proceed": "అర్హత నిర్ధారించి కొనసాగండి",
        "regenerate_salt": "కొత్త బ్లైండింగ్ సాల్ట్ రూపొందించండి",
        "jump_to_step3": "మాస్క్డ్ బ్యాలెట్‌కు వెళ్ళండి",
        "switch_eligible_profile": "ఓటు వేయని అర్హత ప్రొఫైల్ లోడ్ చేయండి",
        "reset_voter_session": "కొత్త సెషన్ ప్రారంభించండి",
        "verify_receipt_explorer": "రసీదును తనిఖీ చేయండి",
        "view_seat_results": "లైవ్ సీటు ఫలితాలు చూడండి",
        "enable_readable_mode": "పెద్ద & స్పష్టమైన మోడ్ ఆన్ చేయండి",
        "open_customizer_text": "UI & టెక్స్ట్ స్టూడియో తెరవండి",
    },
    "ta": {
        "run_diagnostics": "நிலையை மீண்டும் சரிபார்",
        "fix_voter_id_format": "ID-ஐ {hint} என சரிசெய்",
        "sync_profile_fields": "MongoDB பெயர்/தேதியை ஒத்திசை + OCR",
        "run_missing_checks": "விடுபட்ட சோதனைகளை தானாக இயக்கு",
        "use_sandbox_liveness": "சாண்ட்பாக்ஸ் நேரலை சோதனை பயன்படுத்து",
        "recalibrate_gps": "அங்கீகரிக்கப்பட்ட பகுதிக்கு GPS சரிசெய்",
        "verify_and_proceed": "தகுதியை உறுதிசெய்து தொடரவும்",
        "regenerate_salt": "புதிய பிளைண்டிங் சால்ட் உருவாக்கு",
        "jump_to_step3": "மறைக்கப்பட்ட வாக்குச்சீட்டுக்கு செல்",
        "switch_eligible_profile": "வாக்களிக்காத தகுதி சுயவிவரத்தை ஏற்று",
        "reset_voter_session": "புதிய அமர்வு தொடங்கு",
        "verify_receipt_explorer": "ரசீதை சரிபார்க்கவும்",
        "view_seat_results": "நேரலை தொகுதி முடிவுகளைக் காண்க",
        "enable_readable_mode": "பெரிய / தெளிவான பயன்முறையை இயக்கு",
        "open_customizer_text": "UI & உரை ஸ்டுடியோவை திற",
    },
    "mr": {
        "run_diagnostics": "स्थिती पुन्हा तपासा",
        "fix_voter_id_format": "आयडी {hint} मध्ये दुरुस्त करा",
        "sync_profile_fields": "MongoDB नाव/तारीख जुळवा + OCR",
        "run_missing_checks": "राहिलेल्या तपासण्या आपोआप पूर्ण करा",
        "use_sandbox_liveness": "सँडबॉक्स लाईव्हनेस तपासणी वापरा",
        "recalibrate_gps": "अधिकृत क्षेत्रात GPS रीकॅलिब्रेट करा",
        "verify_and_proceed": "पात्रता तपासून पुढे जा",
        "regenerate_salt": "नवीन ब्लाइंडिंग सॉल्ट तयार करा",
        "jump_to_step3": "मास्क्ड मतपत्रिकेवर जा",
        "switch_eligible_profile": "पात्र मतदान न केलेले प्रोफाइल लोड करा",
        "reset_voter_session": "नवीन सत्र सुरू करा",
        "verify_receipt_explorer": "पावती एक्सप्लोररमध्ये तपासा",
        "view_seat_results": "लाइव्ह जागांचे मताधिक्य पहा",
        "enable_readable_mode": "मोठा आणि स्पष्ट मोड चालू करा",
        "open_customizer_text": "UI आणि मजकूर स्टुडिओ उघडा",
    },
}

HELPDESK_MESSAGES: dict[str, dict[str, dict[str, Any]]] = {
    "en": {
        "DOUBLE_VOTE_OR_NULLIFIER_SPENT": {
            "title": "Duplicate Ballot Blocked by One-Time Nullifier",
            "diagnosis": "The cryptographic nullifier associated with this credential was already spent or is invalid for a new ballot.",
            "steps": [
                "By design, each one-time nullifier can commit exactly one ballot on AZERO VoteChain.",
                "Review your committed receipt in Step 4 / Explorer, or switch to an eligible unvoted profile to continue testing.",
            ],
            "note": "Enforcing single-spend nullifiers guarantees 1-person-1-vote without revealing ballot contents.",
        },
        "CREDENTIAL_ALREADY_ISSUED": {
            "title": "Anonymous Credential Already Issued for This Voter",
            "diagnosis": "MongoDB shows UniqueID Number {voter_id} already claimed its one-time anonymous credential.",
            "steps": [
                "For election security, a second anonymous credential cannot be issued to the same UniqueID Number.",
                "Click 'Load Eligible Unvoted Profile' below to demonstrate a fresh voter journey, or inspect blocked attempts in Module 02/03.",
            ],
            "note": "MongoDB records credential_issued: true strictly to block duplicate claims—without storing the credential or nullifier.",
        },
        "CAMERA_LIVENESS_BLOCKED": {
            "title": "Camera Permission / Biometric Liveness Help",
            "diagnosis": "Browser webcam access may be blocked by permissions, HTTPS policy, or missing camera hardware.",
            "steps": [
                "Click 'Use Sandbox Liveness Check' below to complete simulated blink/head-pose verification without webcam hardware.",
                "Or grant browser camera permission in your address bar and retry 'Use Camera'.",
            ],
            "note": "Camera liveness in Vote for One is simulated locally and never stores biometric video frames.",
        },
        "ACCESSIBILITY_LANGUAGE": {
            "title": "Language, Readability & Accessibility Support",
            "diagnosis": "You can switch Help Desk and portal languages or apply high-contrast / larger typography at any time.",
            "steps": [
                "Use the Help Desk language buttons above or the top bar EN / हिन्दी / বাংলা / తెలుగు selector.",
                "Enable Large / Crisp Mode for spacious spacing and clearer readability without losing your session.",
            ],
            "note": "Switching language or accessibility presets preserves your active verification, credential, and receipt state.",
        },
        "SALT_PRIVACY_QUESTION": {
            "title": "Ballot Masking & Blinding Salt Control",
            "diagnosis": "Your ballot selection is combined with a client-side random blinding salt before computing the SHA-256 masked digest.",
            "steps": [
                "Select any candidate card (including NOTA) in Step 3 to inspect the live SHA-256 masked digest preview.",
                "Optionally regenerate a fresh 128-bit random blinding salt below before casting.",
            ],
            "note": "Even identical candidate selections produce completely unrelated commitment hashes because of your blinding salt.",
        },
        "RECEIPT_VERIFICATION": {
            "title": "Verifiable Receipt & Zero-Linkage Privacy Assurance",
            "diagnosis": "MongoDB stores only credential_issued: true, while your ballot stores a salted SHA-256 commitment paired solely with a one-time nullifier hash.",
            "steps": [
                "Copy your Ballot Commitment Hash from Step 4 (or print the receipt).",
                "Open Module 03 (Auditor Explorer) to confirm your commitment is included in the immutable hash trail.",
            ],
            "note": "Neither administrators nor auditors can trace a ballot commitment hash back to your name or UniqueID Number.",
        },
        "OCR_SCAN_ISSUE": {
            "title": "Document Scan & OCR Extraction Fix",
            "diagnosis": "Simulated OCR extracts UniqueID Number, Full Legal Name, and Date of Birth directly from the submitted documentation preview.",
            "steps": [
                "Confirm your UniqueID Number, Full Legal Name, and DOB match MongoDB before scanning.",
                "Click 'Auto-Run Missing Checks' or 'Sync MongoDB Name & DOB + OCR' below to complete extraction.",
            ],
            "note": "In production, certified government e-KYC OCR validates physical credentials.",
        },
        "ELECTION_PAUSED": {
            "title": "Election Temporarily Paused by Administration",
            "diagnosis": "Ballot casting and new credential issuance are temporarily halted because the election lifecycle state is PAUSED.",
            "steps": [
                "Wait for an Election Administrator to resume voting to ACTIVE in Module 02.",
                "Any verification checks completed in Step 1 remain ready once voting resumes.",
            ],
            "note": "Lifecycle state transitions are logged immutably to the SHA-256 audit chain and cannot be bypassed.",
        },
        "ELECTION_CONCLUDED": {
            "title": "Voting Period Concluded",
            "diagnosis": "This election has officially CONCLUDED, so new credentials and ballots are permanently locked.",
            "steps": [
                "Inspect constituency winners and final winning/losing margins in Module 05 (Seat Results).",
                "Verify any saved voting receipt commitment hash in Module 03 (Auditor Explorer).",
            ],
            "note": "Once concluded, no entity can inject late ballots into the finalized ledger.",
        },
        "GPS_GEOFENCE_MISMATCH": {
            "title": "GPS Geofence Location Mismatch",
            "diagnosis": "Location validation blocked out-of-zone coordinates ({distance} km from {zone}, limit {radius} km) and logged a security alert.",
            "steps": [
                "Disable VPNs or mock GPS tools so coordinates match your authorized polling constituency.",
                "Click 'Recalibrate GPS to Authorized Zone' below to lock simulated geofence coordinates inside your registered seat.",
            ],
            "note": "Out-of-zone attempts are audited as integrity alerts; this demo lets you recalibrate back into your registered zone.",
        },
        "VOTER_ID_FORMAT": {
            "title": "UniqueID Number Formatting Corrected",
            "diagnosis": "Entered ID '{voter_id}' matches registered UniqueID Number '{hint}' once standard hyphens/casing are applied.",
            "steps": [
                "Apply the canonical formatted UniqueID Number ({hint}) and sync fields.",
                "Run any remaining checks and verify eligibility against MongoDB.",
            ],
            "note": "Canonical uppercase hyphenated IDs (e.g. IND-2026-8841) ensure deterministic registry lookup.",
        },
        "VOTER_NOT_FOUND": {
            "title": "UniqueID Number Not Found in MongoDB Registry",
            "diagnosis": "No voter record matching '{voter_id}' was found in the MongoDB voter registry.",
            "steps": [
                "Double-check your UniqueID Number format (example: IND-2026-8841) for missing hyphens or typos.",
                "If you are a new voter, an Admin must add you via Module 02 -> '+ Register Voter', or click below to load an eligible voter profile.",
            ],
            "note": "Unregistered identities cannot obtain anonymous credentials until added to the verified registry.",
        },
        "VOTER_INELIGIBLE": {
            "title": "Voter Marked Ineligible in Registry",
            "diagnosis": "Voter record {voter_id} exists in MongoDB but is currently marked ineligible for this election.",
            "steps": [
                "Contact an Election Administrator to audit and update registry eligibility.",
                "Or load an eligible registered voter profile below to proceed.",
            ],
            "note": "Eligibility flags protect electoral roll integrity before any credential is generated.",
        },
        "DOCUMENT_MISMATCH": {
            "title": "Submitted Name / Date of Birth Mismatch",
            "diagnosis": "Your {fields} did not match the authoritative MongoDB record for UniqueID Number {voter_id}.",
            "steps": [
                "Verify exact spelling and YYYY-MM-DD Date of Birth format.",
                "Click 'Sync MongoDB Name & DOB + OCR' below to align form fields automatically.",
            ],
            "note": "Strict document matching prevents impersonation during Step 1 verification.",
        },
        "INCOMPLETE_CHECKS": {
            "title": "Pending Step 1 Verification Stage(s)",
            "diagnosis": "Verification cannot proceed until these stages finish: {missing}.",
            "steps": [
                "Click 'Auto-Run Missing Checks' below so the AI Help Desk completes OCR, Liveness, and GPS checks automatically.",
                "Then click 'Verify Eligibility & Continue'.",
            ],
            "note": "All three checks must report Passed before MongoDB marks your session ready for Step 2.",
        },
        "MISSING_CREDENTIAL_IN_SESSION": {
            "title": "Anonymous Credential Missing in Active Session",
            "diagnosis": "Step 3 requires an unspent anonymous credential token and nullifier in browser memory.",
            "steps": [
                "Return to Step 2 to generate your credential or restart a fresh session if the page reloaded mid-flow.",
            ],
            "note": "Credentials remain purely in client memory—MongoDB never links credentials to your name.",
        },
        "BALLOT_CANDIDATE_MISSING": {
            "title": "Select a Candidate (or NOTA) to Enable Ballot Casting",
            "diagnosis": "Your anonymous credential is active, but no candidate card is selected on the ballot yet.",
            "steps": [
                "Choose any candidate card (including None of the Above / NOTA) in Step 3 to preview the salted SHA-256 digest.",
                "Click 'Cast Masked Ballot' to record your vote and receive your verifiable receipt.",
            ],
            "note": "Casting remains disabled until you explicitly confirm a selection.",
        },
        "SYSTEM_HEALTHY": {
            "title": "All System & Verification Checks Healthy",
            "diagnosis": "Election is ACTIVE, your voter fields match MongoDB, and all required verification stages are ready.",
            "steps": [
                "Click the primary action button below to advance smoothly to the next voting step.",
            ],
            "note": "Zero blockers detected in the active session.",
        },
        "OUT_OF_SCOPE_VOTING_ONLY": {
            "title": "Voting-System-Only Assistant",
            "diagnosis": "I am built exclusively for the AZERO VoteChain – Vote for One voting system and cannot answer unrelated queries or non-voting demo inputs.",
            "steps": [
                "Ask about voter eligibility, UniqueID lookup, OCR scan, 2-blink camera liveness, or GPS geofence checks.",
                "Or ask about anonymous credentials, masked ballots, verifiable receipts, Admin/Auditor OTP, architecture, or seat results.",
            ],
            "note": "Scope guard active: this AI Help Desk answers only AZERO VoteChain voting questions.",
        },
    },
    "hi": {
        "DOUBLE_VOTE_OR_NULLIFIER_SPENT": {
            "title": "वन-टाइम नलिफायर द्वारा डुप्लीकेट मतपत्र रोका गया",
            "diagnosis": "इस क्रेडेंशियल से जुड़ा क्रिप्टोग्राफ़िक नलिफायर पहले ही उपयोग हो चुका है या नए मतपत्र के लिए अमान्य है।",
            "steps": [
                "AZERO VoteChain के नियम के अनुसार एक नलिफायर केवल एक ही मत दर्ज कर सकता है।",
                "चरण 4 / एक्सप्लोरर में अपनी मौजूदा रसीद जांचें या परीक्षण के लिए एक पात्र अनवोटेड प्रोफ़ाइल लोड करें।",
            ],
            "note": "नलिफायर सुरक्षा मतदाता की पसंद बताए बिना 1-व्यक्ति-1-वोट सुनिश्चित करती है।",
        },
        "CREDENTIAL_ALREADY_ISSUED": {
            "title": "इस मतदाता को गुमनाम क्रेडेंशियल पहले ही जारी हो चुका है",
            "diagnosis": "MongoDB रिकॉर्ड के अनुसार मतदाता आईडी {voter_id} पहले ही अपना एकल-उपयोग गुमनाम क्रेडेंशियल प्राप्त कर चुका है।",
            "steps": [
                "चुनाव सुरक्षा के लिए एक ही मतदाता आईडी को दूसरा क्रेडेंशियल नहीं दिया जा सकता।",
                "नई मतदान प्रक्रिया देखने के लिए नीचे 'पात्र अनवोटेड प्रोफ़ाइल लोड करें' पर क्लिक करें।",
            ],
            "note": "MongoDB केवल डुप्लीकेट रोकथाम के लिए credential_issued: true सहेजता है—टोकन या नलिफायर नहीं।",
        },
        "CAMERA_LIVENESS_BLOCKED": {
            "title": "कैमरा अनुमति / बायोमेट्रिक लाइवनेस सहायता",
            "diagnosis": "ब्राउज़र अनुमति, HTTPS नीति या कैमरा हार्डवेयर न होने से वेबकैम ब्लॉक हो सकता है।",
            "steps": [
                "बिना वेबकैम के सिम्युलेटेड लाइवनेस जांच पूरी करने के लिए 'सैंडबॉक्स लाइवनेस जांच उपयोग करें' पर क्लिक करें।",
                "या एड्रेस बार से कैमरा अनुमति देकर पुनः प्रयास करें।",
            ],
            "note": "डेमो मोड में लाइवनेस जांच लोकल स्तर पर होती है और कोई वीडियो सहेजा नहीं जाता।",
        },
        "ACCESSIBILITY_LANGUAGE": {
            "title": "भाषा, पठनीयता और एक्सेसिबिलिटी सहायता",
            "diagnosis": "आप किसी भी समय सहायता डेस्क या पोर्टल की भाषा बदल सकते हैं और बड़ा स्पष्ट लेआउट चुन सकते हैं।",
            "steps": [
                "ऊपर दिए भाषा बटन (EN, हिन्दी, বাংলা, తెలుగు, தமிழ், मराठी) में से अपनी पसंदीदा भाषा चुनें।",
                "आरामदायक बड़े टेक्स्ट के लिए 'बड़ा और स्पष्ट मोड चालू करें' पर क्लिक करें।",
            ],
            "note": "भाषा या थीम बदलने पर आपका वर्तमान सत्यापन और रसीद सुरक्षित रहती है।",
        },
        "SALT_PRIVACY_QUESTION": {
            "title": "मतपत्र मास्किंग और ब्लाइंडिंग सॉल्ट नियंत्रण",
            "diagnosis": "SHA-256 मास्क्ड डाइजेस्ट बनाने से पहले आपकी पसंद को एक रैंडम ब्लाइंडिंग सॉल्ट के साथ मिलाया जाता है।",
            "steps": [
                "लाइव मास्क्ड डाइजेस्ट देखने के लिए चरण 3 में किसी उम्मीदवार या NOTA को चुनें।",
                "मतदान से पहले नया 128-बिट रैंडम सॉल्ट बनाने के लिए नीचे बटन का उपयोग करें।",
            ],
            "note": "सॉल्ट के कारण एक ही उम्मीदवार को दिए दो वोटों के कमिटमेंट हैश भी बिल्कुल अलग होते हैं।",
        },
        "RECEIPT_VERIFICATION": {
            "title": "सत्यापन योग्य रसीद और शून्य-संबद्धता गोपनीयता",
            "diagnosis": "MongoDB केवल credential_issued: true रखता है, जबकि आपका मतपत्र केवल गुमनाम नलिफायर और SHA-256 कमिटमेंट सहेजता है।",
            "steps": [
                "चरण 4 से अपना Ballot Commitment Hash कॉपी करें या रसीद प्रिंट करें।",
                "मॉड्यूल 03 (ऑडिटर एक्सप्लोरर) में जाकर हैश ट्रेल में अपनी रसीद की पुष्टि करें।",
            ],
            "note": "कोई भी एडमिन या ऑडिटर कमिटमेंट हैश को आपके नाम या वोटर आईडी से नहीं जोड़ सकता।",
        },
        "OCR_SCAN_ISSUE": {
            "title": "दस्तावेज़ स्कैन और OCR सुधार",
            "diagnosis": "सिम्युलेटेड OCR दस्तावेज़ पूर्वावलोकन से वोटर आईडी, पूरा नाम और जन्म तिथि निकालता है।",
            "steps": [
                "सुनिश्चित करें कि आईडी, नाम और जन्म तिथि MongoDB रिकॉर्ड से मेल खाते हैं।",
                "तुरंत ठीक करने के लिए नीचे 'लंबित जांच स्वतः पूरी करें' या 'नाम/जन्मतिथि मिलाएं' पर क्लिक करें।",
            ],
            "note": "प्रोडक्शन में प्रमाणित सरकारी e-KYC OCR का उपयोग होगा।",
        },
        "ELECTION_PAUSED": {
            "title": "प्रशासन द्वारा चुनाव अस्थायी रूप से रोका गया है",
            "diagnosis": "चुनाव स्थिति PAUSED होने के कारण नया क्रेडेंशियल और मतदान अस्थायी रूप से बंद है।",
            "steps": [
                "मॉड्यूल 02 में चुनाव प्रशासक द्वारा स्थिति ACTIVE होने की प्रतीक्षा करें।",
                "चरण 1 की पूरी की गई जांचें चुनाव शुरू होते ही तैयार रहेंगी।",
            ],
            "note": "चुनाव स्थिति में हर बदलाव अपरिवर्तनीय हैश चेन में दर्ज होता है।",
        },
        "ELECTION_CONCLUDED": {
            "title": "मतदान अवधि समाप्त (CONCLUDED)",
            "diagnosis": "यह चुनाव आधिकारिक रूप से समाप्त हो चुका है, इसलिए नए मतपत्र स्थायी रूप से बंद हैं।",
            "steps": [
                "मॉड्यूल 05 (सीट परिणाम) में विजेताओं और वोट अंतर की जांच करें।",
                "मॉड्यूल 03 (ऑडिटर एक्सप्लोरर) में अपनी रसीद का कमिटमेंट हैश सत्यापित करें।",
            ],
            "note": "चुनाव समाप्त होने के बाद कोई भी नया वोट नहीं जोड़ा जा सकता।",
        },
        "GPS_GEOFENCE_MISMATCH": {
            "title": "GPS जियोफेंस स्थान बेमेल",
            "diagnosis": "निर्धारित क्षेत्र से बाहर होने के कारण लोकेशन जांच अवरुद्ध हुई ({zone} से {distance} किमी दूर, सीमा {radius} किमी)।",
            "steps": [
                "VPN या मॉक लोकेशन बंद करें ताकि निर्देशांक आपके मतदान क्षेत्र के अंदर रहें।",
                "अधिकृत क्षेत्र में निर्देशांक लॉक करने के लिए 'अधिकृत क्षेत्र में GPS री-कैलिब्रेट करें' पर क्लिक करें।",
            ],
            "note": "क्षेत्र-बाह्य प्रयास सुरक्षा अलर्ट के रूप में ऑडिट में दर्ज होते हैं; डेमो में आप इसे री-कैलिब्रेट कर सकते हैं।",
        },
        "VOTER_ID_FORMAT": {
            "title": "मतदाता आईडी प्रारूप सुधार उपलब्ध",
            "diagnosis": "दर्ज आईडी '{voter_id}' मानक डैश व अक्षरों के साथ पंजीकृत आईडी '{hint}' से मेल खाती है।",
            "steps": [
                "आईडी को '{hint}' में ठीक करने के लिए नीचे बटन पर क्लिक करें।",
                "बाकी जांचें पूरी कर MongoDB सत्यापन पर आगे बढ़ें।",
            ],
            "note": "सही कैपिटल और डैश प्रारूप (जैसे IND-2026-8841) त्वरित मिलान सुनिश्चित करता है।",
        },
        "VOTER_NOT_FOUND": {
            "title": "MongoDB रजिस्ट्री में मतदाता आईडी नहीं मिली",
            "diagnosis": "MongoDB मतदाता रजिस्ट्री में '{voter_id}' से मेल खाने वाला कोई रिकॉर्ड नहीं मिला।",
            "steps": [
                "अपनी वोटर आईडी (उदाहरण: IND-2026-8841) में डैश या टाइपिंग त्रुटि जांचें।",
                "नए मतदाता को मॉड्यूल 02 से जोड़ा जा सकता है, या नीचे क्लिक कर पात्र प्रोफ़ाइल लोड करें।",
            ],
            "note": "पंजीकृत रिकॉर्ड के बिना गुमनाम क्रेडेंशियल जारी नहीं किया जा सकता।",
        },
        "VOTER_INELIGIBLE": {
            "title": "मतदाता रिकॉर्ड अपात्र चिह्नित है",
            "diagnosis": "मतदाता रिकॉर्ड {voter_id} मौजूद है लेकिन इस चुनाव के लिए अपात्र है।",
            "steps": [
                "पात्रता अद्यतन करने के लिए चुनाव प्रशासक से संपर्क करें।",
                "या जारी रखने के लिए नीचे से एक पात्र मतदाता प्रोफ़ाइल चुनें।",
            ],
            "note": "पात्रता जांच चुनाव सूची की शुद्धता बनाए रखती है।",
        },
        "DOCUMENT_MISMATCH": {
            "title": "दर्ज नाम या जन्म तिथि का बेमेल होना",
            "diagnosis": "आपका {fields} आईडी {voter_id} के MongoDB रिकॉर्ड से मेल नहीं खाया।",
            "steps": [
                "नाम की वर्तनी और YYYY-MM-DD जन्म तिथि प्रारूप जांचें।",
                "सही डेटा भरने व OCR करने के लिए 'MongoDB नाम/जन्मतिथि मिलाएं + OCR' पर क्लिक करें।",
            ],
            "note": "सख्त दस्तावेज़ मिलान चरण 1 में प्रतिरूपण को रोकता है।",
        },
        "INCOMPLETE_CHECKS": {
            "title": "चरण 1 की सत्यापन जांचें लंबित हैं",
            "diagnosis": "आगे बढ़ने से पहले ये जांचें पूरी करनी आवश्यक हैं: {missing}।",
            "steps": [
                "OCR, लाइवनेस और GPS जांच स्वतः पूरी करने के लिए 'लंबित जांच स्वतः पूरी करें' पर क्लिक करें।",
                "फिर 'पात्रता सत्यापित करें और आगे बढ़ें' दबाएं।",
            ],
            "note": "चरण 2 में जाने के लिए तीनों जांचों का सफल होना जरूरी है।",
        },
        "MISSING_CREDENTIAL_IN_SESSION": {
            "title": "सक्रिय सत्र में गुमनाम क्रेडेंशियल उपलब्ध नहीं",
            "diagnosis": "चरण 3 के लिए ब्राउज़र मेमोरी में अनखर्च गुमनाम क्रेडेंशियल टोकन होना आवश्यक है।",
            "steps": [
                "क्रेडेंशियल बनाने के लिए चरण 2 पर लौटें या नया सत्र शुरू करें।",
            ],
            "note": "क्रेडेंशियल केवल आपकी ब्राउज़र मेमोरी में रहता है—नाम के साथ डेटाबेस में नहीं।",
        },
        "BALLOT_CANDIDATE_MISSING": {
            "title": "मतदान के लिए उम्मीदवार (या NOTA) चुनें",
            "diagnosis": "आपका गुमनाम क्रेडेंशियल तैयार है, लेकिन अभी कोई उम्मीदवार चुना नहीं गया है।",
            "steps": [
                "सॉल्टेड SHA-256 पूर्वावलोकन देखने के लिए किसी भी उम्मीदवार या NOTA कार्ड पर क्लिक करें।",
                "फिर 'मास्क्ड मत डालें' दबाकर अपनी रसीद प्राप्त करें।",
            ],
            "note": "स्पष्ट चयन किए बिना मतपत्र जमा नहीं किया जा सकता।",
        },
        "SYSTEM_HEALTHY": {
            "title": "सभी सिस्टम और सत्यापन जांचें सही हैं",
            "diagnosis": "चुनाव ACTIVE है, आपके विवरण MongoDB से मेल खाते हैं और सभी आवश्यक जांचें पूरी हैं।",
            "steps": [
                "अगले चरण पर बढ़ने के लिए नीचे मुख्य बटन पर क्लिक करें।",
            ],
            "note": "सक्रिय सत्र में कोई अवरोध नहीं मिला।",
        },
        "OUT_OF_SCOPE_VOTING_ONLY": {
            "title": "केवल मतदान प्रणाली सहायता",
            "diagnosis": "यह AI सहायता डेस्क केवल AZERO VoteChain – Vote for One मतदान प्रणाली के लिए बनाया गया है और गैर-मतदान या बाहरी प्रश्नों का उत्तर नहीं दे सकता।",
            "steps": [
                "मतदाता पात्रता, UniqueID, OCR, 2-ब्लिंक कैमरा लाइवनेस या GPS जांच के बारे में पूछें।",
                "या गुमनाम क्रेडेंशियल, मास्क्ड मतपत्र, रसीद, एडमिन/ऑडिटर OTP या सीट परिणामों के बारे में पूछें।",
            ],
            "note": "दायरा नियम सक्रिय: केवल मतदान प्रणाली से जुड़े प्रश्न ही पूछे जा सकते हैं।",
        },
    },
    "bn": {
        "DOUBLE_VOTE_OR_NULLIFIER_SPENT": {
            "title": "ওয়ান-টাইম নালিফায়ার দ্বারা ডুপ্লিকেট ব্যালট বাতিল হয়েছে",
            "diagnosis": "এই ক্রেডেনশিয়ালের সাথে যুক্ত নালিফায়ার ইতিমধ্যেই ব্যবহৃত হয়েছে অথবা নতুন ব্যালটের জন্য বৈধ নয়।",
            "steps": [
                "নিয়ম অনুযায়ী প্রতিটি নালিফায়ার কেবল একটি ভোটই জমা দিতে পারে।",
                "ধাপ ৪ বা এক্সপ্লোরারে আপনার রসিদ দেখুন অথবা পরীক্ষার জন্য অন্য একটি যোগ্য প্রোফাইল লোড করুন।",
            ],
            "note": "একবার-ব্যবহারযোগ্য নালিফায়ার পরিচয় গোপন রেখে ১-ব্যক্তি-১-ভোট নিশ্চিত করে।",
        },
        "CREDENTIAL_ALREADY_ISSUED": {
            "title": "এই ভোটারের বেনামী ক্রেডেনশিয়াল আগেই তৈরি হয়েছে",
            "diagnosis": "MongoDB রেকর্ডে ভোটার আইডি {voter_id} ইতিমধ্যেই তার এককালীন বেনামী ক্রেডেনশিয়াল নিয়েছে।",
            "steps": [
                "নিরাপত্তার কারণে একই ভোটার আইডিতে দ্বিতীয় ক্রেডেনশিয়াল দেওয়া যায় না।",
                "নতুন ভোটদান দেখতে নিচে 'যোগ্য অব্যবহৃত প্রোফাইল লোড করুন' ক্লিক করুন।",
            ],
            "note": "MongoDB কেবল credential_issued: true সংরক্ষণ করে—কোনো টোকেন বা নালিফায়ার নয়।",
        },
        "CAMERA_LIVENESS_BLOCKED": {
            "title": "ক্যামেরা অনুমতি ও লাইভনেস সহায়তা",
            "diagnosis": "ব্রাউজারের ক্যামেরা অনুমতি বন্ধ থাকলে বা ওয়েবক্যাম না থাকলে লাইভ ক্যামেরা কাজ নাও করতে পারে।",
            "steps": [
                "ওয়েবক্যাম ছাড়াই সিমুলেটেড পরীক্ষা সম্পন্ন করতে 'স্যান্ডবক্স লাইভনেস পরীক্ষা চালান' ক্লিক করুন।",
                "অথবা ব্রাউজারের অ্যাড্রেস বার থেকে ক্যামেরার অনুমতি দিন।",
            ],
            "note": "ডেমোতে লাইভনেস পরীক্ষা লোকালি সম্পন্ন হয় এবং কোনো ভিডিও সংরক্ষণ করা হয় না।",
        },
        "ACCESSIBILITY_LANGUAGE": {
            "title": "ভাষা, পঠনযোগ্যতা ও অ্যাক্সেসিবিলিটি সহায়তা",
            "diagnosis": "আপনি যেকোনো সময় হেল্প ডেস্ক ও পোর্টালের ভাষা পরিবর্তন বা বড় ফন্ট চালু করতে পারেন।",
            "steps": [
                "উপরের ভাষা বোতামগুলো থেকে আপনার পছন্দের ভাষা বেছে নিন।",
                "বড় ও স্পষ্ট লেখার জন্য নিচে 'বড় ও স্পষ্ট মোড চালু করুন' ক্লিক করুন।",
            ],
            "note": "ভাষা বা থিম বদলালেও আপনার চলমান সেশন ও রসিদ অক্ষত থাকবে।",
        },
        "SALT_PRIVACY_QUESTION": {
            "title": "ব্যালট মাস্কিং ও ব্লাইন্ডিং সল্ট নিয়ন্ত্রণ",
            "diagnosis": "SHA-256 মাস্কড ডাইজেস্ট তৈরির আগে আপনার পছন্দের সাথে একটি র‍্যান্ডম ব্লাইন্ডিং সল্ট যোগ করা হয়।",
            "steps": [
                "ডাইজেস্ট দেখতে ধাপ ৩-এ কোনো প্রার্থী বা NOTA নির্বাচন করুন।",
                "ভোট দেওয়ার আগে নতুন ১২৮-বিট সল্ট তৈরি করতে নিচের বোতামে ক্লিক করুন।",
            ],
            "note": "সল্টের কারণে একই প্রার্থীকে দেওয়া দুটি ভোটের হ্যাশও সম্পূর্ণ আলাদা হয়।",
        },
        "RECEIPT_VERIFICATION": {
            "title": "যাচাইযোগ্য রসিদ ও পরিচয়-বিচ্ছিন্ন গোপনীয়তা",
            "diagnosis": "MongoDB কেবল credential_issued: true রাখে এবং আপনার ব্যালটে শুধু নালিফায়ার ও SHA-256 কমিটমেন্ট থাকে।",
            "steps": [
                "ধাপ ৪ থেকে আপনার Ballot Commitment Hash কপি করুন বা রসিদ প্রিন্ট করুন।",
                "অডিটর এক্সপ্লোরারে (মডিউল ০৩) হ্যাশ চেইনে অন্তর্ভুক্তি নিশ্চিত করুন।",
            ],
            "note": "অ্যাডমিন বা অডিটর কেউই কমিটমেন্ট হ্যাশ থেকে আপনার নাম জানতে পারেন না।",
        },
        "OCR_SCAN_ISSUE": {
            "title": "নথি স্ক্যান ও OCR সমাধান",
            "diagnosis": "সিমুলেটেড OCR আপনার নথি প্রিভিউ থেকে ভোটার আইডি, নাম ও জন্ম তারিখ সংগ্রহ করে।",
            "steps": [
                "ভোটার আইডি, নাম ও জন্ম তারিখ MongoDB রেকর্ডের সাথে সঠিক আছে কিনা দেখুন।",
                "স্বয়ংক্রিয় সমাধানের জন্য নিচে 'বাকি পরীক্ষা স্বয়ংক্রিয়ভাবে চালান' ক্লিক করুন।",
            ],
            "note": "প্রোডাকশনে অনুমোদিত সরকারি e-KYC OCR ব্যবহৃত হবে।",
        },
        "ELECTION_PAUSED": {
            "title": "প্রশাসন সাময়িকভাবে নির্বাচন স্থগিত করেছে",
            "diagnosis": "নির্বাচন অবস্থা PAUSED থাকায় নতুন ক্রেডেনশিয়াল ও ভোটদান সাময়িকভাবে বন্ধ আছে।",
            "steps": [
                "অ্যাডমিন কনসোল (মডিউল ০২) থেকে নির্বাচন ACTIVE হওয়া পর্যন্ত অপেক্ষা করুন।",
                "ধাপ ১-এর সম্পন্ন পরীক্ষাগুলো পুনরায় সক্রিয় হলেই প্রস্তুত থাকবে।",
            ],
            "note": "নির্বাচন অবস্থার প্রতিটি পরিবর্তন হ্যাশ চেইনে লিপিবদ্ধ হয়।",
        },
        "ELECTION_CONCLUDED": {
            "title": "ভোটগ্রহণের সময় সমাপ্ত (CONCLUDED)",
            "diagnosis": "নির্বাচন আনুষ্ঠানিকভাবে সমাপ্ত হওয়ায় নতুন ভোটগ্রহণ স্থায়ীভাবে বন্ধ রয়েছে।",
            "steps": [
                "মডিউল ০৫ (আসন ফলাফল)-এ বিজয়ী ও ভোটের ব্যবধান দেখুন।",
                "মডিউল ০৩ (অডিটর এক্সপ্লোরার)-এ আপনার রসিদের হ্যাশ যাচাই করুন।",
            ],
            "note": "ভোট সমাপ্তির পর কোনো নতুন ব্যালট যোগ করা সম্ভব নয়।",
        },
        "GPS_GEOFENCE_MISMATCH": {
            "title": "GPS জিওফেন্স অবস্থান অমিল",
            "diagnosis": "অনুমোদিত এলাকার বাইরে থাকায় অবস্থান যাচাই বাতিল হয়েছে ({zone} থেকে {distance} কিমি দূরে, সীমা {radius} কিমি)।",
            "steps": [
                "VPN বা মক GPS বন্ধ করে সঠিক নির্বাচনী এলাকায় থাকুন।",
                "সঠিক এলাকায় ফিরতে নিচে 'অনুমোদিত এলাকায় GPS রিক্যালিব্রেট করুন' ক্লিক করুন।",
            ],
            "note": "বাইরের চেষ্টাগুলো অডিট লগে সতর্কতা হিসেবে সংরক্ষিত হয়; ডেমোতে আপনি এটি রিক্যালিব্রেট করতে পারবেন।",
        },
        "VOTER_ID_FORMAT": {
            "title": "ভোটার আইডি ফরম্যাট সংশোধন",
            "diagnosis": "প্রদত্ত আইডি '{voter_id}' সঠিক হাইফেন ও বড় হাতের অক্ষরে '{hint}'-এর সাথে মিলেছে।",
            "steps": [
                "আইডি '{hint}' হিসেবে ঠিক করতে নিচের বোতামে ক্লিক করুন।",
                "বাকি পরীক্ষা সম্পন্ন করে MongoDB যাচাইয়ে যান।",
            ],
            "note": "সঠিক হাইফেনযুক্ত আইডি দ্রুত রেকর্ড খুঁজে পেতে সাহায্য করে।",
        },
        "VOTER_NOT_FOUND": {
            "title": "MongoDB রেজিস্ট্রিতে ভোটার আইডি পাওয়া যায়নি",
            "diagnosis": "'{voter_id}'-এর সাথে মিল আছে এমন কোনো ভোটার রেকর্ড পাওয়া যায়নি।",
            "steps": [
                "আপনার ভোটার আইডি (যেমন: IND-2026-8841) সঠিক আছে কিনা পরীক্ষা করুন।",
                "অ্যাডমিন মডিউল ০২ থেকে নতুন ভোটার যোগ করতে পারেন অথবা নিচে থেকে যোগ্য প্রোফাইল লোড করুন।",
            ],
            "note": "নিবন্ধিত পরিচয় ছাড়া বেনামী ক্রেডেনশিয়াল দেওয়া যায় না।",
        },
        "VOTER_INELIGIBLE": {
            "title": "ভোটার অযোগ্য হিসেবে চিহ্নিত",
            "diagnosis": "ভোটার রেকর্ড {voter_id} পাওয়া গেছে তবে এই নির্বাচনে অযোগ্য হিসেবে চিহ্নিত।",
            "steps": [
                "তালিকা যাচাইয়ের জন্য নির্বাচন প্রশাসকের সাথে যোগাযোগ করুন।",
                "অথবা নিচে থেকে একটি যোগ্য প্রোফাইল লোড করুন।",
            ],
            "note": "যোগ্যতা যাচাই নির্বাচনী তালিকার স্বচ্ছতা রক্ষা করে।",
        },
        "DOCUMENT_MISMATCH": {
            "title": "নাম বা জন্ম তারিখের অমিল",
            "diagnosis": "আপনার {fields} ভোটার আইডি {voter_id}-এর MongoDB রেকর্ডের সাথে মেলেনি।",
            "steps": [
                "বানান এবং YYYY-MM-DD জন্ম তারিখ যাচাই করুন।",
                "তথ্য ঠিক করে OCR চালাতে নিচে 'MongoDB নাম ও জন্মতারিখ মেলান + OCR' ক্লিক করুন।",
            ],
            "note": "কঠোর নথি যাচাই ছদ্মবেশ রোধ করে।",
        },
        "INCOMPLETE_CHECKS": {
            "title": "ধাপ ১-এর পরীক্ষা এখনো বাকি আছে",
            "diagnosis": "এগিয়ে যাওয়ার আগে এই ধাপগুলো সম্পন্ন করা প্রয়োজন: {missing}।",
            "steps": [
                "সব পরীক্ষা স্বয়ংক্রিয়ভাবে সম্পন্ন করতে নিচে 'বাকি পরীক্ষা স্বয়ংক্রিয়ভাবে চালান' ক্লিক করুন।",
                "তারপর 'যোগ্যতা যাচাই করে এগিয়ে যান' ক্লিক করুন।",
            ],
            "note": "ধাপ ২-এ যেতে তিনটি পরীক্ষাই সফল হওয়া আবশ্যক।",
        },
        "MISSING_CREDENTIAL_IN_SESSION": {
            "title": "বর্তমান সেশনে বেনামী ক্রেডেনশিয়াল নেই",
            "diagnosis": "ধাপ ৩-এর জন্য ব্রাউজার মেমরিতে অব্যবহৃত ক্রেডেনশিয়াল টোকেন থাকা প্রয়োজন।",
            "steps": [
                "ধাপ ২-এ ফিরে ক্রেডেনশিয়াল তৈরি করুন অথবা নতুন সেশন শুরু করুন।",
            ],
            "note": "ক্রেডেনশিয়াল কেবল ব্রাউজার মেমরিতেই থাকে—ডাটাবেসে নামের সাথে সংযুক্ত হয় না।",
        },
        "BALLOT_CANDIDATE_MISSING": {
            "title": "ভোট দিতে প্রার্থী বা NOTA নির্বাচন করুন",
            "diagnosis": "আপনার ক্রেডেনশিয়াল সক্রিয়, কিন্তু এখনো কোনো প্রার্থী নির্বাচন করা হয়নি।",
            "steps": [
                "মাস্কড ডাইজেস্ট দেখতে ধাপ ৩-এ কোনো প্রার্থী বা NOTA কার্ড নির্বাচন করুন।",
                "এরপর ভোট জমা দিয়ে রসিদ সংগ্রহ করুন।",
            ],
            "note": "সুস্পষ্ট নির্বাচন ছাড়া ব্যালট জমা দেওয়া যাবে না।",
        },
        "SYSTEM_HEALTHY": {
            "title": "সব সিস্টেম ও যাচাই পরীক্ষা স্বাভাবিক রয়েছে",
            "diagnosis": "নির্বাচন ACTIVE, তথ্য MongoDB-এর সাথে মিলেছে এবং প্রয়োজনীয় পরীক্ষাগুলো সম্পন্ন হয়েছে।",
            "steps": [
                "পরবর্তী ধাপে যেতে নিচের মূল বোতামে ক্লিক করুন।",
            ],
            "note": "বর্তমান সেশনে কোনো বাধা পাওয়া যায়নি।",
        },
        "OUT_OF_SCOPE_VOTING_ONLY": {
            "title": "শুধুমাত্র ভোটিং সিস্টেম সহায়তা",
            "diagnosis": "এই AI হেল্প ডেস্কটি শুধুমাত্র AZERO VoteChain – Vote for One ভোটিং সিস্টেমের জন্য তৈরি এবং ভোটের বাইরের কোনো প্রশ্নের উত্তর দিতে পারে না।",
            "steps": [
                "ভোটার যোগ্যতা, UniqueID, OCR, ২-ব্লিঙ্ক ক্যামেরা লাইভনেস বা GPS যাচাই সম্পর্কে জিজ্ঞাসা করুন।",
                "অথবা বেনামী ক্রেডেনশিয়াল, মাস্কড ব্যালট, রসিদ, অ্যাডমিন/অডিটর OTP বা আসন ফলাফল সম্পর্কে জিজ্ঞাসা করুন।",
            ],
            "note": "সীমা সুরক্ষা সক্রিয়: শুধুমাত্র ভোটিং সিস্টেম সম্পর্কিত প্রশ্ন গ্রহণযোগ্য।",
        },
    },
    "te": {
        "DOUBLE_VOTE_OR_NULLIFIER_SPENT": {
            "title": "వన్-టైమ్ నల్లిఫయర్ ద్వారా డబుల్ ఓటు నిరోధించబడింది",
            "diagnosis": "ఈ క్రెడెన్షియల్‌కు సంబంధించిన నల్లిఫయర్ ఇప్పటికే వినియోగించబడింది లేదా కొత్త బ్యాలెట్‌కు చెల్లదు.",
            "steps": [
                "నియమం ప్రకారం ప్రతి నల్లిఫయర్ కేవలం ఒకే బ్యాలెట్‌ను మాత్రమే నమోదు చేయగలదు.",
                "దశ 4 / ఎక్స్‌ప్లోరర్‌లో మీ రసీదును చూడండి లేదా పరీక్ష కోసం ఓటు వేయని ప్రొఫైల్ లోడ్ చేయండి.",
            ],
            "note": "మీ ఎంపికను బయటపెట్టకుండా 1-వ్యక్తి-1-ఓటు నియమాన్ని నల్లిఫయర్ రక్షిస్తుంది.",
        },
        "CREDENTIAL_ALREADY_ISSUED": {
            "title": "ఈ ఓటర్‌కు అనామక క్రెడెన్షియల్ ఇప్పటికే జారీ అయింది",
            "diagnosis": "ఓటర్ ID {voter_id} ఇప్పటికే తన వన్-టైమ్ అనామక క్రెడెన్షియల్ పొందిందని MongoDB చూపిస్తోంది.",
            "steps": [
                "భద్రత కోసం ఒకే ఓటర్ IDకి రెండవ క్రెడెన్షియల్ జారీ చేయబడదు.",
                "కొత్త ఓటింగ్ ప్రయాణాన్ని చూసేందుకు కింద 'ఓటు వేయని అర్హత ప్రొఫైల్ లోడ్ చేయండి' నొక్కండి.",
            ],
            "note": "MongoDB డూప్లికేట్‌లను ఆపేందుకు credential_issued: true మాత్రమే సేవ్ చేస్తుంది.",
        },
        "CAMERA_LIVENESS_BLOCKED": {
            "title": "కెమెరా అనుమతి & లైవ్‌నెస్ సహాయం",
            "diagnosis": "బ్రౌజర్ అనుమతి నిలిపివేత లేదా వెబ్‌క్యామ్ లేకపోవడం వల్ల కెమెరా ఆగిపోవచ్చు.",
            "steps": [
                "వెబ్‌క్యామ్ లేకుండానే తనిఖీ పూర్తి చేయడానికి 'శాండ్‌బాక్స్ లైవ్‌నెస్ ఉపయోగించండి' క్లిక్ చేయండి.",
                "లేదా అడ్రస్ బార్‌లో కెమెరా అనుమతి ఇచ్చి మళ్ళీ ప్రయత్నించండి.",
            ],
            "note": "డెమోలో లైవ్‌నెస్ తనిఖీ స్థానికంగా జరుగుతుంది; వీడియో సేవ్ కాదు.",
        },
        "ACCESSIBILITY_LANGUAGE": {
            "title": "భాష, చదవడానికి సౌలభ్యం & యాక్సెసిబిలిటీ",
            "diagnosis": "మీరు ఎప్పుడైనా హెల్ప్ డెస్క్ మరియు పోర్టల్ భాషను మార్చవచ్చు లేదా పెద్ద అక్షరాల మోడ్ ఎంచుకోవచ్చు.",
            "steps": [
                "పైనున్న భాషా బటన్లలో మీకు నచ్చిన భాషను ఎంచుకోండి.",
                "పెద్ద, స్పష్టమైన వీక్షణ కోసం 'పెద్ద & స్పష్టమైన మోడ్ ఆన్ చేయండి' నొక్కండి.",
            ],
            "note": "భాష లేదా థీమ్ మార్చినా మీ ప్రస్తుత ధృవీకరణ మరియు రసీదు అలాగే ఉంటాయి.",
        },
        "SALT_PRIVACY_QUESTION": {
            "title": "బ్యాలెట్ మాస్కింగ్ & బ్లైండింగ్ సాల్ట్ నియంత్రణ",
            "diagnosis": "SHA-256 మాస్క్డ్ డైజెస్ట్ లెక్కించే ముందు మీ ఎంపికకు యాదృచ్ఛిక బ్లైండింగ్ సాల్ట్ జతచేయబడుతుంది.",
            "steps": [
                "లైవ్ డైజెస్ట్ చూడటానికి దశ 3లో అభ్యర్థి లేదా NOTA ఎంచుకోండి.",
                "ఓటు వేసే ముందు కొత్త 128-బిట్ సాల్ట్ కోసం కింద బటన్ క్లిక్ చేయండి.",
            ],
            "note": "సాల్ట్ వల్ల ఒకే అభ్యర్థికి వేసిన రెండు ఓట్ల హ్యాష్‌లు కూడా పూర్తిగా భిన్నంగా ఉంటాయి.",
        },
        "RECEIPT_VERIFICATION": {
            "title": "ధృవీకరించదగిన రసీదు & గోప్యతా హామీ",
            "diagnosis": "MongoDB లో కేవలం credential_issued: true మాత్రమే ఉంటుంది; బ్యాలెట్‌లో నల్లిఫయర్ మరియు SHA-256 కమిట్‌మెంట్ మాత్రమే సేవ్ అవుతాయి.",
            "steps": [
                "దశ 4 నుండి మీ Ballot Commitment Hash కాపీ చేయండి లేదా రసీదు ప్రింట్ చేయండి.",
                "ఆడిటర్ ఎక్స్‌ప్లోరర్ (మాడ్యూల్ 03) లో హ్యాష్ చెయిన్ చేరికను నిర్ధారించండి.",
            ],
            "note": "కమిట్‌మెంట్ హ్యాష్‌ను మీ పేరు లేదా ఓటర్ IDతో ఎవరూ అనుసంధానించలేరు.",
        },
        "OCR_SCAN_ISSUE": {
            "title": "పత్రం స్కాన్ & OCR పరిష్కారం",
            "diagnosis": "సిమ్యులేటెడ్ OCR మీ పత్రం ప్రివ్యూ నుండి ఓటర్ ID, పేరు మరియు పుట్టిన తేదీని సంగ్రహిస్తుంది.",
            "steps": [
                "ఓటర్ ID, పేరు మరియు పుట్టిన తేదీ MongoDB రికార్డుతో సరిపోలుతున్నాయో చూడండి.",
                "స్వయంచాలకంగా పరిష్కరించడానికి కింద 'మిగిలిన తనిఖీలు స్వయంచాలకంగా చేయండి' క్లిక్ చేయండి.",
            ],
            "note": "ప్రొడక్షన్‌లో ప్రభుత్వ e-KYC OCR ఉపయోగించబడుతుంది.",
        },
        "ELECTION_PAUSED": {
            "title": "ఎన్నికను పరిపాలన తాత్కాలికంగా నిలిపివేసింది",
            "diagnosis": "ఎన్నిక స్థితి PAUSED లో ఉన్నందున కొత్త క్రెడెన్షియల్‌లు మరియు ఓటింగ్ తాత్కాలికంగా ఆపబడింది.",
            "steps": [
                "మాడ్యూల్ 02 ద్వారా అడ్మిన్ తిరిగి ACTIVE చేసేవరకు వేచి ఉండండి.",
                "దశ 1 లో పూర్తి చేసిన తనిఖీలు ఎన్నిక ప్రారంభమైన తర్వాత సిద్ధంగా ఉంటాయి.",
            ],
            "note": "స్థితి మార్పులన్నీ మార్చలేని హ్యాష్ చెయిన్‌లో నమోదవుతాయి.",
        },
        "ELECTION_CONCLUDED": {
            "title": "ఓటింగ్ సమయం ముగిసింది (CONCLUDED)",
            "diagnosis": "ఎన్నిక అధికారికంగా ముగిసినందున కొత్త ఓట్లు శాశ్వతంగా లాక్ చేయబడ్డాయి.",
            "steps": [
                "మాడ్యూల్ 05 (సీటు ఫలితాలు) లో విజేతలు మరియు మెజారిటీ చూడండి.",
                "మాడ్యూల్ 03 లో మీ రసీదు హ్యాష్‌ను తనిఖీ చేయండి.",
            ],
            "note": "ఎన్నిక ముగిసిన తర్వాత కొత్త బ్యాలెట్లు చేర్చడం అసాధ్యం.",
        },
        "GPS_GEOFENCE_MISMATCH": {
            "title": "GPS జియోఫెన్స్ స్థాన అసమానత",
            "diagnosis": "అధికృత ప్రాంతం వెలుపల ఉన్నందున స్థాన తనిఖీ నిరోధించబడింది ({zone} నుండి {distance} కి.మీ దూరం, పరిమితి {radius} కి.మీ).",
            "steps": [
                "VPN లేదా మాక్ GPS యాప్‌లను ఆపివేయండి.",
                "సరైన ప్రాంతంలోకి లాక్ చేయడానికి కింద 'అధికృత ప్రాంతానికి GPS రీకాలిబ్రేట్ చేయండి' నొక్కండి.",
            ],
            "note": "బయట నుండి చేసే ప్రయత్నాలు భద్రతా హెచ్చరికలుగా నమోదవుతాయి; డెమోలో మీరు తిరిగి రీకాలిబ్రేట్ చేయవచ్చు.",
        },
        "VOTER_ID_FORMAT": {
            "title": "ఓటర్ ID ఫార్మాట్ సవరణ అందుబాటులో ఉంది",
            "diagnosis": "మీరు నమోదు చేసిన ID '{voter_id}' హైఫన్‌లతో '{hint}' గా సరిపోలుతుంది.",
            "steps": [
                "ID ని '{hint}' గా సరిచేయడానికి కింద బటన్ క్లిక్ చేయండి.",
                "మిగిలిన తనిఖీలు పూర్తి చేసి ముందుకు వెళ్ళండి.",
            ],
            "note": "సరైన ఫార్మాట్ వేగవంతమైన రిజిస్ట్రీ తనిఖీకి సహాయపడుతుంది.",
        },
        "VOTER_NOT_FOUND": {
            "title": "MongoDB రిజిస్ట్రీలో ఓటర్ ID కనుగొనబడలేదు",
            "diagnosis": "MongoDB రిజిస్ట్రీలో '{voter_id}' తో సరిపోయే ఓటర్ రికార్డు కనిపించలేదు.",
            "steps": [
                "మీ ఓటర్ ID (ఉదా: IND-2026-8841) లోని అక్షరాలు లేదా హైఫన్‌లు తనిఖీ చేయండి.",
                "మాడ్యూల్ 02 ద్వారా అడ్మిన్ కొత్త ఓటర్‌ను చేర్చవచ్చు లేదా కింద బటన్ ద్వారా అర్హత ప్రొఫైల్ లోడ్ చేయండి.",
            ],
            "note": "నమోదు లేని గుర్తింపులకు అనామక క్రెడెన్షియల్ ఇవ్వబడదు.",
        },
        "VOTER_INELIGIBLE": {
            "title": "ఓటర్ అనర్హుడిగా గుర్తించబడ్డారు",
            "diagnosis": "ఓటర్ రికార్డు {voter_id} ఉన్నప్పటికీ ఈ ఎన్నికకు అనర్హంగా ఉంది.",
            "steps": [
                "రిజిస్ట్రీ తనిఖీ కోసం ఎన్నికల అధికారిని సంప్రదించండి.",
                "లేదా కింద ఉన్న అర్హత ఓటర్ ప్రొఫైల్ లోడ్ చేయండి.",
            ],
            "note": "అర్హత నిబంధనలు ఓటర్ జాబితా స్వచ్ఛతను కాపాడతాయి.",
        },
        "DOCUMENT_MISMATCH": {
            "title": "పేరు లేదా పుట్టిన తేదీ సరిపోలలేదు",
            "diagnosis": "ఓటర్ ID {voter_id} కోసం మీ {fields} MongoDB రికార్డుతో సరిపోలలేదు.",
            "steps": [
                "స్పెల్లింగ్ మరియు YYYY-MM-DD తేదీ ఫార్మాట్ తనిఖీ చేయండి.",
                "సరిచేసి OCR చేయడానికి 'MongoDB పేరు/తేదీ సమకాలీకరించు + OCR' నొక్కండి.",
            ],
            "note": "దశ 1 లో ఖచ్చితమైన పత్రాల సరిపోలిక అవసరం.",
        },
        "INCOMPLETE_CHECKS": {
            "title": "దశ 1 తనిఖీలు ఇంకా పెండింగ్‌లో ఉన్నాయి",
            "diagnosis": "ముందుకు సాగడానికి ఈ తనిఖీలు పూర్తి కావాలి: {missing}.",
            "steps": [
                "అన్నింటినీ పూర్తి చేయడానికి కింద 'మిగిలిన తనిఖీలు స్వయంచాలకంగా చేయండి' నొక్కండి.",
                "తర్వాత 'అర్హత నిర్ధారించి కొనసాగండి' క్లిక్ చేయండి.",
            ],
            "note": "దశ 2కు వెళ్ళడానికి మూడు తనిఖీలు ఉత్తీర్ణం కావాలి.",
        },
        "MISSING_CREDENTIAL_IN_SESSION": {
            "title": "ప్రస్తుత సెషన్‌లో అనామక క్రెడెన్షియల్ లేదు",
            "diagnosis": "దశ 3 కోసం బ్రౌజర్ మెమరీలో అనామక క్రెడెన్షియల్ టోకెన్ ఉండాలి.",
            "steps": [
                "క్రెడెన్షియల్ పొందడానికి దశ 2కు తిరిగి వెళ్ళండి లేదా కొత్త సెషన్ ప్రారంభించండి.",
            ],
            "note": "క్రెడెన్షియల్‌లు మీ బ్రౌజర్‌లో మాత్రమే ఉంటాయి; పేరుతో సేవ్ చేయబడవు.",
        },
        "BALLOT_CANDIDATE_MISSING": {
            "title": "ఓటు వేయడానికి అభ్యర్థిని (లేదా NOTA) ఎంచుకోండి",
            "diagnosis": "మీ క్రెడెన్షియల్ సిద్ధంగా ఉంది కానీ అభ్యర్థి ఎంపిక ఇంకా జరగలేదు.",
            "steps": [
                "మాస్క్డ్ డైజెస్ట్ చూడటానికి దశ 3లో అభ్యర్థి లేదా NOTA కార్డును ఎంచుకోండి.",
                "తర్వాత 'ఓటు వేయండి' నొక్కి రసీదు పొందండి.",
            ],
            "note": "స్పష్టమైన ఎంపిక లేకుండా ఓటు నమోదు కాదు.",
        },
        "SYSTEM_HEALTHY": {
            "title": "అన్ని సిస్టమ్ మరియు తనిఖీలు సక్రమంగా ఉన్నాయి",
            "diagnosis": "ఎన్నిక ACTIVE లో ఉంది, వివరాలు సరిపోలాయి మరియు అన్ని దశ 1 తనిఖీలు పూర్తయ్యాయి.",
            "steps": [
                "తదుపరి దశకు వెళ్ళడానికి కింద ప్రధాన బటన్ క్లిక్ చేయండి.",
            ],
            "note": "ప్రస్తుత సెషన్‌లో ఎటువంటి లోపాలు లేవు.",
        },
        "OUT_OF_SCOPE_VOTING_ONLY": {
            "title": "ఓటింగ్ సిస్టమ్‌కు మాత్రమే సహాయం",
            "diagnosis": "ఈ AI హెల్ప్ డెస్క్ కేవలం AZERO VoteChain – Vote for One ఓటింగ్ సిస్టమ్ కోసం మాత్రమే రూపొందించబడింది; ఇతర అంశాలకు సమాధానం ఇవ్వదు.",
            "steps": [
                "ఓటర్ అర్హత, UniqueID, OCR, 2-బ్లింక్ కెమెరా లైవ్‌నెస్ లేదా GPS తనిఖీ గురించి అడగండి.",
                "లేదా అనామక క్రెడెన్షియల్, మాస్క్డ్ బ్యాలెట్, రసీదు, అడ్మిన్/ఆడిటర్ OTP లేదా సీటు ఫలితాల గురించి అడగండి.",
            ],
            "note": "పరిధి నియమం: కేవలం ఓటింగ్ సిస్టమ్ ప్రశ్నలకు మాత్రమే అనుమతి ఉంది.",
        },
    },
    "ta": {
        "DOUBLE_VOTE_OR_NULLIFIER_SPENT": {
            "title": "ஒருமுறை நல்லிஃபையர் மூலம் இரட்டை வாக்கு தடுக்கப்பட்டது",
            "diagnosis": "இந்த சான்றுடன் இணைக்கப்பட்ட நல்லிஃபையர் ஏற்கனவே பயன்படுத்தப்பட்டது அல்லது புதிய வாக்குக்கு செல்லாது.",
            "steps": [
                "விதிப்படி ஒரு நல்லிஃபையர் ஒரு வாக்கை மட்டுமே பதிவு செய்ய முடியும்.",
                "படி 4 / எக்ஸ்ப்ளோரரில் உங்கள் ரசீதை பார்க்கவும் அல்லது வாக்களிக்காத சுயவிவரத்தை ஏற்றவும்.",
            ],
            "note": "தனிப்பட்ட விருப்பத்தை வெளிப்படுத்தாமல் 1-நபர்-1-வாக்கு பாதுகாக்கப்படுகிறது.",
        },
        "CREDENTIAL_ALREADY_ISSUED": {
            "title": "இந்த வாக்காளருக்கு அநாமதேய சான்று ஏற்கனவே வழங்கப்பட்டது",
            "diagnosis": "வாக்காளர் ID {voter_id} ஏற்கனவே தனது ஒருமுறை சான்றைப் பெற்றுவிட்டதாக MongoDB காட்டுகிறது.",
            "steps": [
                "பாதுகாப்புக்காக ஒரே வாக்காளர் ID-க்கு இரண்டாவது சான்று வழங்கப்படாது.",
                "புதிய வாக்களிப்பை பார்க்க கீழே 'வாக்களிக்காத தகுதி சுயவிவரத்தை ஏற்று' என்பதைக் கிளிக் செய்க.",
            ],
            "note": "MongoDB credential_issued: true என்பதை மட்டுமே சேமிக்கும்; சான்று அல்லது நல்லிஃபையரை சேமிக்காது.",
        },
        "CAMERA_LIVENESS_BLOCKED": {
            "title": "கேமரா அனுமதி & நேரலை சோதனை உதவி",
            "diagnosis": "உலாவி கேமரா அனுமதி மறுக்கப்பட்டதால் அல்லது கேமரா இல்லாததால் நேரலை வீடியோ இயங்காமல் இருக்கலாம்.",
            "steps": [
                "கேமரா இல்லாமல் சோதனையை முடிக்க 'சாண்ட்பாக்ஸ் நேரலை சோதனை பயன்படுத்து' என்பதைக் கிளிக் செய்க.",
                "அல்லது உலாவி முகவரிப் பட்டியில் கேமரா அனுமதி வழங்கவும்.",
            ],
            "note": "இந்த டெமோவில் நேரலை சோதனை உள்ளூரிலேயே நடக்கிறது; எந்த வீடியோவும் சேமிக்கப்படாது.",
        },
        "ACCESSIBILITY_LANGUAGE": {
            "title": "மொழி, வாசிப்புத் திறன் & அணுகல்தன்மை உதவி",
            "diagnosis": "உதவி மையம் மற்றும் தளத்தின் மொழியை எப்போது வேண்டுமானாலும் மாற்றலாம் அல்லது பெரிய எழுத்து முறையை இயக்கலாம்.",
            "steps": [
                "மேலே உள்ள மொழி பொத்தான்களில் உங்கள் மொழியைத் தேர்ந்தெடுக்கவும்.",
                "பெரிய, தெளிவான எழுத்துகளுக்கு கீழே 'பெரிய / தெளிவான பயன்முறையை இயக்கு' கிளிக் செய்க.",
            ],
            "note": "மொழி மாற்றினால் உங்கள் தற்போதைய சரிபார்ப்பு மற்றும் ரசீது மாறாது.",
        },
        "SALT_PRIVACY_QUESTION": {
            "title": "வாக்குச்சீட்டு மறைப்பு & பிளைண்டிங் சால்ட் கட்டுப்பாடு",
            "diagnosis": "SHA-256 டைஜெஸ்ட் உருவாக்குவதற்கு முன் உங்கள் தேர்வுடன் சீரற்ற சால்ட் சேர்க்கப்படுகிறது.",
            "steps": [
                "மறைக்கப்பட்ட டைஜெஸ்டை பார்க்க படி 3-ல் ஒரு வேட்பாளர் அல்லது NOTA-வைத் தேர்ந்தெடுக்கவும்.",
                "வாக்களிப்பதற்கு முன் புதிய 128-பிட் சால்ட் உருவாக்க கீழே உள்ள பொத்தானை அழுத்தவும்.",
            ],
            "note": "சால்ட் காரணமாக ஒரே வேட்பாளருக்கு அளிக்கும் இரு வாக்குகளின் ஹாஷ்களும் முற்றிலும் மாறுபடும்.",
        },
        "RECEIPT_VERIFICATION": {
            "title": "சரிபார்க்கக்கூடிய ரசீது & முழுமையான தனியுரிமை",
            "diagnosis": "MongoDB credential_issued: true மட்டுமே வைத்திருக்கும்; உங்கள் வாக்கு நல்லிஃபையர் மற்றும் SHA-256 கமிட்மெண்ட்டாக மட்டும் சேமிக்கப்படும்.",
            "steps": [
                "படி 4-ல் உள்ள Ballot Commitment Hash-ஐ நகலெடுக்கவும் அல்லது ரசீதை அச்சிடவும்.",
                "ஆடிட்டர் எக்ஸ்ப்ளோரரில் (பகுதி 03) ஹாஷ் சங்கிலியில் உங்கள் ரசீதை உறுதிப்படுத்தவும்.",
            ],
            "note": "உங்கள் பெயர் அல்லது ID உடன் உங்கள் வாக்கை யாராலும் இணைக்க முடியாது.",
        },
        "OCR_SCAN_ISSUE": {
            "title": "ஆவண ஸ்கேன் & OCR சரிசெய்தல்",
            "diagnosis": "உருவகப்படுத்தப்பட்ட OCR உங்கள் ஆவண மாதிரியிலிருந்து ID, பெயர் மற்றும் பிறந்த தேதியைப் பெறுகிறது.",
            "steps": [
                "ID, பெயர் மற்றும் பிறந்த தேதி MongoDB பதிவுடன் பொருந்துவதை உறுதிசெய்க.",
                "உடனடி சரிசெய்தலுக்கு கீழே உள்ள பொத்தானைக் கிளிக் செய்க.",
            ],
            "note": "நடைமுறைப் பயன்பாட்டில் அங்கீகரிக்கப்பட்ட அரசு e-KYC OCR பயன்படுத்தப்படும்.",
        },
        "ELECTION_PAUSED": {
            "title": "தேர்தல் நிர்வாகத்தால் தற்காலிகமாக நிறுத்தப்பட்டுள்ளது",
            "diagnosis": "தேர்தல் நிலை PAUSED என உள்ளதால் புதிய சான்றுகளும் வாக்குப்பதிவும் தற்காலிகமாக நிறுத்தப்பட்டுள்ளன.",
            "steps": [
                "நிர்வாகி பகுதி 02-ல் தேர்தலை ACTIVE என மாற்றும் வரை காத்திருக்கவும்.",
                "படி 1-ல் முடிந்த சோதனைகள் மீண்டும் தொடங்கும்போது தயாராக இருக்கும்.",
            ],
            "note": "தேர்தல் நிலை மாற்றங்கள் அனைத்தும் ஹாஷ் சங்கிலியில் பதிவு செய்யப்படுகின்றன.",
        },
        "ELECTION_CONCLUDED": {
            "title": "வாக்குப்பதிவு காலம் முடிவடைந்தது (CONCLUDED)",
            "diagnosis": "தேர்தல் அதிகாரப்பூர்வமாக முடிந்ததால் புதிய வாக்குப்பதிவு நிரந்தரமாகப் பூட்டப்பட்டுள்ளது.",
            "steps": [
                "பகுதி 05-ல் தொகுதி வெற்றியாளர்கள் மற்றும் வாக்கு வித்தியாசங்களைக் காண்க.",
                "பகுதி 03-ல் உங்கள் வாக்கு ரசீது ஹாஷைச் சரிபார்க்கவும்.",
            ],
            "note": "தேர்தல் முடிந்த பிறகு புதிய வாக்குகளைச் சேர்க்க முடியாது.",
        },
        "GPS_GEOFENCE_MISMATCH": {
            "title": "GPS ஜியோஃபென்ஸ் இருப்பிட முரண்பாடு",
            "diagnosis": "அனுமதிக்கப்பட்ட பகுதிக்கு வெளியே இருப்பதால் இடம் தடுக்கப்பட்டது ({zone} இலிருந்து {distance} கி.மீ, வரம்பு {radius} கி.மீ).",
            "steps": [
                "VPN அல்லது போலி GPS கருவிகளை நிறுத்தவும்.",
                "உங்கள் தொகுதிக்குள் சரியாக அமைக்க 'அங்கீகரிக்கப்பட்ட பகுதிக்கு GPS சரிசெய்' என்பதைக் கிளிக் செய்க.",
            ],
            "note": "வெளியிலிருந்து வரும் முயற்சிகள் பாதுகாப்பு எச்சரிக்கையாக பதிவு செய்யப்படுகின்றன.",
        },
        "VOTER_ID_FORMAT": {
            "title": "வாக்காளர் ID வடிவமைப்பு சரிசெய்யப்பட்டது",
            "diagnosis": "நீங்கள் உள்ளிட்ட '{voter_id}' என்பது '{hint}' என்ற பதிவு செய்யப்பட்ட ID உடன் பொருந்துகிறது.",
            "steps": [
                "ID-ஐ '{hint}' என சரிசெய்ய கீழே உள்ள பொத்தானை அழுத்தவும்.",
                "மீதமுள்ள சோதனைகளை முடித்து MongoDB சரிபார்ப்புக்குச் செல்லவும்.",
            ],
            "note": "சரியான வடிவமைப்பு (எ.கா. IND-2026-8841) பதிவேட்டை எளிதாகக் கண்டறிய உதவும்.",
        },
        "VOTER_NOT_FOUND": {
            "title": "MongoDB பதிவேட்டில் வாக்காளர் ID கிடைக்கவில்லை",
            "diagnosis": "'{voter_id}' உடன் பொருந்தும் வாக்காளர் பதிவு MongoDB-ல் இல்லை.",
            "steps": [
                "உங்கள் வாக்காளர் ID-ஐ (உதா: IND-2026-8841) சரியாகச் சரிபார்க்கவும்.",
                "நிர்வாகி பகுதி 02-ல் புதிய வாக்காளரைச் சேர்க்கலாம் அல்லது கீழே தகுதி சுயவிவரத்தை ஏற்றலாம்.",
            ],
            "note": "பதிவு செய்யப்படாத நபர்களுக்கு அநாமதேய சான்று வழங்கப்படாது.",
        },
        "VOTER_INELIGIBLE": {
            "title": "வாக்காளர் தகுதியற்றவர் எனக் குறிக்கப்பட்டுள்ளார்",
            "diagnosis": "பதிவு {voter_id} உள்ளது ஆனால் இந்தத் தேர்தலில் தகுதியற்றதாக உள்ளது.",
            "steps": [
                "தகுதியைச் சரிபார்க்க தேர்தல் நிர்வாகியைத் தொடர்பு கொள்ளவும்.",
                "அல்லது கீழே உள்ள தகுதி சுயவிவரத்தைத் தேர்ந்தெடுக்கவும்.",
            ],
            "note": "தகுதி விதிகள் வாக்காளர் பட்டியலின் நேர்மையைப் பாதுகாக்கின்றன.",
        },
        "DOCUMENT_MISMATCH": {
            "title": "பெயர் அல்லது பிறந்த தேதி பொருந்தவில்லை",
            "diagnosis": "வாக்காளர் ID {voter_id}-க்கான உங்கள் {fields} MongoDB பதிவுடன் பொருந்தவில்லை.",
            "steps": [
                "பெயர் எழுத்துப்பிழை மற்றும் YYYY-MM-DD தேதி வடிவமைப்பைச் சரிபார்க்கவும்.",
                "சரிசெய்து OCR செய்ய 'MongoDB பெயர்/தேதியை ஒத்திசை + OCR' கிளிக் செய்க.",
            ],
            "note": "படி 1 ஆவணப் பொருத்தம் ஆள்மாறாட்டத்தைத் தடுக்கிறது.",
        },
        "INCOMPLETE_CHECKS": {
            "title": "படி 1 சோதனைகள் நிலுவையில் உள்ளன",
            "diagnosis": "தொடர இந்த சோதனைகள் முடிய வேண்டும்: {missing}.",
            "steps": [
                "அனைத்தையும் தானாக முடிக்க 'விடுபட்ட சோதனைகளை தானாக இயக்கு' கிளிக் செய்க.",
                "பிறகு 'தகுதியை உறுதிசெய்து தொடரவும்' அழுத்தவும்.",
            ],
            "note": "படி 2-க்குச் செல்ல மூன்று சோதனைகளும் தேர்ச்சி பெற வேண்டும்.",
        },
        "MISSING_CREDENTIAL_IN_SESSION": {
            "title": "நடப்பு அமர்வில் அநாமதேய சான்று இல்லை",
            "diagnosis": "படி 3-க்கு உலாவி நினைவகத்தில் செலவழிக்கப்படாத சான்று டோக்கன் தேவை.",
            "steps": [
                "சான்று பெற படி 2-க்குச் செல்லவும் அல்லது புதிய அமர்வு தொடங்கவும்.",
            ],
            "note": "சான்றுகள் உங்கள் உலாவியில் மட்டுமே இருக்கும்; பெயருடன் சேமிக்கப்படாது.",
        },
        "BALLOT_CANDIDATE_MISSING": {
            "title": "வாக்களிக்க வேட்பாளர் (அல்லது NOTA) தேர்ந்தெடுக்கவும்",
            "diagnosis": "உங்கள் சான்று தயாராக உள்ளது, ஆனால் இன்னும் வேட்பாளர் தேர்ந்தெடுக்கப்படவில்லை.",
            "steps": [
                "மறைக்கப்பட்ட டைஜெஸ்ட் பார்க்க ஒரு வேட்பாளர் அல்லது NOTA-வைக் கிளிக் செய்க.",
                "பிறகு வாக்கைச் செலுத்தி ரசீதைப் பெறவும்.",
            ],
            "note": "தெளிவான தேர்வு இல்லாமல் வாக்கு பதிவு செய்யப்படாது.",
        },
        "SYSTEM_HEALTHY": {
            "title": "அனைத்து சோதனைகளும் சரியாக உள்ளன",
            "diagnosis": "தேர்தல் ACTIVE ஆக உள்ளது, விவரங்கள் பொருந்துகின்றன மற்றும் சோதனைகள் தயாராக உள்ளன.",
            "steps": [
                "அடுத்த படிக்குச் செல்ல கீழே உள்ள முதன்மை பொத்தானை அழுத்தவும்.",
            ],
            "note": "நடப்பு அமர்வில் எந்தத் தடையும் இல்லை.",
        },
        "OUT_OF_SCOPE_VOTING_ONLY": {
            "title": "வாக்களிப்பு அமைப்புக்கு மட்டும் உதவி",
            "diagnosis": "இந்த AI உதவி மையம் AZERO VoteChain – Vote for One வாக்களிப்பு அமைப்புக்காக மட்டுமே உருவாக்கப்பட்டது; தொடர்பில்லாத கேள்விகளுக்கு பதிலளிக்காது.",
            "steps": [
                "வாக்காளர் தகுதி, UniqueID, OCR, 2-பிளிங்க் கேமரா லைவ்னஸ் அல்லது GPS சரிபார்ப்பு பற்றி கேளுங்கள்.",
                "அல்லது அநாமதேய சான்று, மறைக்கப்பட்ட வாக்குச்சீட்டு, ரசீது, நிர்வாகி/தணிக்கையாளர் OTP அல்லது தொகுதி முடிவுகள் பற்றி கேளுங்கள்.",
            ],
            "note": "எல்லை விதி: வாக்களிப்பு அமைப்பு சார்ந்த கேள்விகள் மட்டுமே ஏற்கப்படும்.",
        },
    },
    "mr": {
        "DOUBLE_VOTE_OR_NULLIFIER_SPENT": {
            "title": "वन-टाइम नलिफायरमुळे दुबार मत नाकारले",
            "diagnosis": "या क्रेडेंशियलशी जोडलेला नलिफायर आधीच वापरला गेला आहे किंवा नवीन मतपत्रिकेसाठी अवैध आहे.",
            "steps": [
                "नियमानुसार प्रत्येक नलिफायर फक्त एकच मत नोंदवू शकतो.",
                "पायरी ४ / एक्सप्लोररमध्ये तुमची पावती तपासा किंवा पुढील चाचणीसाठी पात्र प्रोफाइल लोड करा.",
            ],
            "note": "ओळख व पसंती उघड न करता १-व्यक्ती-१-मत नियमाचे रक्षण केले जाते.",
        },
        "CREDENTIAL_ALREADY_ISSUED": {
            "title": "या मतदाराला निनावी क्रेडेंशियल आधीच दिले आहे",
            "diagnosis": "MongoDB नुसार मतदार आयडी {voter_id} ने आपले एक-वेळचे निनावी क्रेडेंशियल आधीच घेतले आहे.",
            "steps": [
                "निवडणूक सुरक्षेसाठी एकाच आयडीला दुसरे क्रेडेंशियल देता येत नाही.",
                "नवीन मतदार प्रवास पाहण्यासाठी खाली 'पात्र मतदान न केलेले प्रोफाइल लोड करा' वर क्लिक करा.",
            ],
            "note": "MongoDB मध्ये फक्त credential_issued: true जतन होते—टोकन किंवा नलिफायर नाही.",
        },
        "CAMERA_LIVENESS_BLOCKED": {
            "title": "कॅमेरा परवानगी व लाईव्हनेस मदत",
            "diagnosis": "ब्राउझर परवानगी नाकारल्यास किंवा वेबकॅम नसल्यास थेट कॅमेरा बंद राहू शकतो.",
            "steps": [
                "कॅमेराशिवाय तपासणी पूर्ण करण्यासाठी 'सँडबॉक्स लाईव्हनेस तपासणी वापरा' वर क्लिक करा.",
                "किंवा ब्राउझर अ‍ॅड्रेस बारमधून कॅमेरा परवानगी द्या.",
            ],
            "note": "डेमोमध्ये लाईव्हनेस तपासणी स्थानिक पातळीवर होते आणि कोणताही व्हिडिओ जतन केला जात नाही.",
        },
        "ACCESSIBILITY_LANGUAGE": {
            "title": "भाषा, वाचनीयता आणि सुलभता मदत",
            "diagnosis": "तुम्ही कधीही मदत डेस्क किंवा पोर्टलची भाषा बदलू शकता व मोठा स्पष्ट फॉन्ट निवडू शकता.",
            "steps": [
                "वरील भाषा बटणांमधून तुमची पसंतीची भाषा निवडा.",
                "मोठ्या आणि सुस्पष्ट अक्षरांसाठी 'मोठा आणि स्पष्ट मोड चालू करा' वर क्लिक करा.",
            ],
            "note": "भाषा बदलल्यास तुमची चालू पडताळणी आणि पावती कायम राहते.",
        },
        "SALT_PRIVACY_QUESTION": {
            "title": "मतपत्रिका मास्किंग व ब्लाइंडिंग सॉल्ट नियंत्रण",
            "diagnosis": "SHA-256 मास्क्ड डायजेस्ट तयार करण्यापूर्वी तुमच्या निवडीसोबत रँडम ब्लाइंडिंग सॉल्ट जोडला जातो.",
            "steps": [
                "डायजेस्ट पाहण्यासाठी पायरी ३ मध्ये उमेदवार किंवा NOTA निवडा.",
                "मत देण्यापूर्वी नवीन १२८-बिट सॉल्ट तयार करण्यासाठी खालील बटण दाबा.",
            ],
            "note": "सॉल्टमुळे एकाच उमेदवाराला दिलेल्या दोन मतांचे हॅशही पूर्णपणे वेगळे असतात.",
        },
        "RECEIPT_VERIFICATION": {
            "title": "पडताळणीयोग्य पावती आणि शून्य-संलग्न गोपनीयता",
            "diagnosis": "MongoDB मध्ये फक्त credential_issued: true असते तर मतपत्रिकेत केवळ नलिफायर आणि SHA-256 कमिटमेंट जतन होते.",
            "steps": [
                "पायरी ४ मधून तुमचा Ballot Commitment Hash कॉपी करा किंवा पावती प्रिंट करा.",
                "मॉड्यूल ०३ (ऑडिटर एक्सप्लोरर) मध्ये हॅश चेनमधील समावेश तपासा.",
            ],
            "note": "प्रशासक किंवा ऑडिटर कोणीही कमिटमेंट हॅशवरून तुमचे नाव शोधू शकत नाही.",
        },
        "OCR_SCAN_ISSUE": {
            "title": "दस्तऐवज स्कॅन आणि OCR दुरुस्ती",
            "diagnosis": "सिम्युलेटेड OCR तुमच्या कागदपत्र पूर्वावलोकनातून आयडी, पूर्ण नाव आणि जन्मतारीख वाचतो.",
            "steps": [
                "मतदार आयडी, नाव आणि जन्मतारीख MongoDB नोंदीशी जुळते का ते पहा.",
                "लगेच पूर्ण करण्यासाठी खालील बटणावर क्लिक करा.",
            ],
            "note": "प्रत्यक्ष उत्पादनात प्रमाणित सरकारी e-KYC OCR वापरले जाईल.",
        },
        "ELECTION_PAUSED": {
            "title": "निवडणूक प्रशासनाकडून तात्पुरती थांबवली आहे",
            "diagnosis": "निवडणूक स्थिती PAUSED असल्याने नवीन क्रेडेंशियल व मतदान तात्पुरते बंद आहे.",
            "steps": [
                "मॉड्यूल ०२ मधून प्रशासकाने स्थिती ACTIVE करेपर्यंत प्रतीक्षा करा.",
                "पायरी १ मध्ये पूर्ण झालेल्या तपासण्या मतदान सुरू होताच तयार राहतील.",
            ],
            "note": "निवडणुकीतील प्रत्येक स्थिती बदल हॅश चेनमध्ये नोंदवला जातो.",
        },
        "ELECTION_CONCLUDED": {
            "title": "मतदानाची वेळ संपली आहे (CONCLUDED)",
            "diagnosis": "निवडणूक अधिकृतपणे संपल्यामुळे नवीन मतदान कायमचे बंद झाले आहे.",
            "steps": [
                "मॉड्यूल ०५ मध्ये विजयी उमेदवार व मताधिक्य पहा.",
                "मॉड्यूल ०३ मध्ये तुमच्या पावतीचा हॅश तपासा.",
            ],
            "note": "निवडणूक संपल्यानंतर कोणतेही नवीन मत जोडता येत नाही.",
        },
        "GPS_GEOFENCE_MISMATCH": {
            "title": "GPS जिओफेन्स ठिकाण जुळले नाही",
            "diagnosis": "अधिकृत क्षेत्राबाहेर असल्याने स्थान पडताळणी अडवली गेली ({zone} पासून {distance} किमी दूर, मर्यादा {radius} किमी).",
            "steps": [
                "VPN किंवा बनावट GPS टूल्स बंद करा.",
                "अधिकृत क्षेत्रात सेट करण्यासाठी 'अधिकृत क्षेत्रात GPS रीकॅलिब्रेट करा' वर क्लिक करा.",
            ],
            "note": "क्षेत्राबाहेरील प्रयत्न सुरक्षा अलर्ट म्हणून नोंदवले जातात; डेमोमध्ये तुम्ही रीकॅलिब्रेट करू शकता.",
        },
        "VOTER_ID_FORMAT": {
            "title": "मतदार आयडी फॉरमॅट दुरुस्त केला",
            "diagnosis": "प्रविष्ट केलेला आयडी '{voter_id}' योग्य डॅश व अक्षरांसह नोंदणीकृत आयडी '{hint}' शी जुळतो.",
            "steps": [
                "आयडी '{hint}' मध्ये दुरुस्त करण्यासाठी खाली क्लिक करा.",
                "राहिलेल्या तपासण्या पूर्ण करून पुढे जा.",
            ],
            "note": "योग्य मोठे अक्षर आणि डॅश (उदा. IND-2026-8841) अचूक शोध सुनिश्चित करतात.",
        },
        "VOTER_NOT_FOUND": {
            "title": "MongoDB रजिस्ट्रीमध्ये मतदार आयडी सापडला नाही",
            "diagnosis": "'{voter_id}' शी जुळणारी कोणतीही नोंद MongoDB मतदार यादीत सापडली नाही.",
            "steps": [
                "तुमचा मतदार आयडी (उदा: IND-2026-8841) योग्य आहे का ते तपासा.",
                "प्रशासक मॉड्यूल ०२ मधून नवीन मतदार जोडू शकतात किंवा खालील बटणाने पात्र प्रोफाइल लोड करा.",
            ],
            "note": "नोंदणी नसलेल्या ओळखीस निनावी क्रेडेंशियल दिले जात नाही.",
        },
        "VOTER_INELIGIBLE": {
            "title": "मतदार अपात्र म्हणून नोंदवलेला आहे",
            "diagnosis": "नोंद {voter_id} उपलब्ध आहे परंतु या निवडणुकीसाठी ती अपात्र आहे.",
            "steps": [
                "पात्रता अद्ययावत करण्यासाठी निवडणूक प्रशासकाशी संपर्क साधा.",
                "किंवा खालील बटणावरून पात्र मतदार प्रोफाइल निवडा.",
            ],
            "note": "पात्रता तपासणी मतदार यादीची अचूकता जपते.",
        },
        "DOCUMENT_MISMATCH": {
            "title": "नाव किंवा जन्मतारीख जुळत नाही",
            "diagnosis": "मतदार आयडी {voter_id} साठी तुमचे {fields} MongoDB नोंदीशी जुळले नाही.",
            "steps": [
                "नावाचे स्पेलिंग आणि YYYY-MM-DD जन्मतारीख तपासा.",
                "दुरुस्त करून OCR करण्यासाठी 'MongoDB नाव/तारीख जुळवा + OCR' वर क्लिक करा.",
            ],
            "note": "पायरी १ मधील काटेकोर जुळणी तोतयागिरी रोखते.",
        },
        "INCOMPLETE_CHECKS": {
            "title": "पायरी १ मधील तपासण्या बाकी आहेत",
            "diagnosis": "पुढे जाण्यासाठी या तपासण्या पूर्ण होणे गरजेचे आहे: {missing}.",
            "steps": [
                "सर्व तपासण्या पूर्ण करण्यासाठी 'राहिलेल्या तपासण्या आपोआप पूर्ण करा' क्लिक करा.",
                "त्यानंतर 'पात्रता तपासून पुढे जा' वर क्लिक करा.",
            ],
            "note": "पायरी २ मध्ये जाण्यासाठी तिन्ही तपासण्या उत्तीर्ण होणे आवश्यक आहे.",
        },
        "MISSING_CREDENTIAL_IN_SESSION": {
            "title": "सक्रिय सत्रात निनावी क्रेडेंशियल उपलब्ध नाही",
            "diagnosis": "पायरी ३ साठी ब्राउझर मेमरीमध्ये न वापरलेला क्रेडेंशियल टोकन आवश्यक आहे.",
            "steps": [
                "क्रेडेंशियल तयार करण्यासाठी पायरी २ वर जा किंवा नवीन सत्र सुरू करा.",
            ],
            "note": "क्रेडेंशियल्स केवळ तुमच्या ब्राउझर मेमरीमध्येच राहतात.",
        },
        "BALLOT_CANDIDATE_MISSING": {
            "title": "मतदानासाठी उमेदवार (किंवा NOTA) निवडा",
            "diagnosis": "तुमचे निनावी क्रेडेंशियल तयार आहे, परंतु अद्याप उमेदवार निवडलेला नाही.",
            "steps": [
                "मास्क्ड डायजेस्ट पाहण्यासाठी पायरी ३ मध्ये उमेदवार किंवा NOTA निवडा.",
                "त्यानंतर मत नोंदवून पावती मिळवा.",
            ],
            "note": "उमेदवार निवडल्याशिवाय मतपत्रिका सादर करता येत नाही.",
        },
        "SYSTEM_HEALTHY": {
            "title": "सर्व सिस्टीम आणि पडताळणी तपासण्या योग्य आहेत",
            "diagnosis": "निवडणूक ACTIVE आहे, माहिती MongoDB शी जुळते आणि सर्व तपासण्या पूर्ण आहेत.",
            "steps": [
                "पुढील पायरीवर जाण्यासाठी खालील मुख्य बटणावर क्लिक करा.",
            ],
            "note": "सध्याच्या सत्रात कोणताही अडथळा नाही.",
        },
        "OUT_OF_SCOPE_VOTING_ONLY": {
            "title": "केवळ मतदान प्रणालीसाठी सहाय्य",
            "diagnosis": "हा AI मदत डेस्क फक्त AZERO VoteChain – Vote for One मतदान प्रणालीसाठीच बनवला आहे आणि इतर विषयांवरील प्रश्नांची उत्तरे देऊ शकत नाही.",
            "steps": [
                "मतदार पात्रता, UniqueID, OCR, २-ब्लिंक कॅमेरा लाईव्हनेस किंवा GPS तपासणीबद्दल विचारा.",
                "किंवा निनावी क्रेडेंशियल, मास्क्ड मतपत्रिका, पावती, अॅडमिन/ऑडिटर OTP किंवा मतदारसंघ निकालांबद्दल विचारा.",
            ],
            "note": "मर्यादा नियम सक्रिय: फक्त मतदान प्रणालीसंबंधित प्रश्नच विचारता येतील.",
        },
    },
}


def localize_helpdesk_report(
    lang: str,
    issue_code: str,
    severity: str,
    actions: list[dict[str, str]],
    params: dict[str, Any],
    diagnostics: dict[str, Any],
) -> dict[str, Any]:
    """Format a localized Help Desk diagnostic payload for the requested language."""
    clean_lang = lang if lang in SUPPORTED_HELPDESK_LANGS else "en"
    lang_pack = HELPDESK_MESSAGES.get(clean_lang, HELPDESK_MESSAGES["en"])
    entry = lang_pack.get(issue_code) or HELPDESK_MESSAGES["en"][issue_code]
    act_dict = ACTION_LABELS.get(clean_lang, ACTION_LABELS["en"])
    field_dict = FIELD_LABELS.get(clean_lang, FIELD_LABELS["en"])

    missing_keys = params.get("missing_keys") or []
    mismatch_keys = params.get("mismatch_keys") or []
    fmt_params = {
        "voter_id": params.get("voter_id") or ("—" if clean_lang != "en" else "empty input"),
        "hint": params.get("hint") or "",
        "distance": params.get("distance", 0),
        "radius": params.get("radius", 25.0),
        "zone": params.get("zone") or field_dict["zone_fallback"],
        "missing": ", ".join(field_dict[k] for k in missing_keys if k in field_dict),
        "fields": " & ".join(field_dict[k] for k in mismatch_keys if k in field_dict) or field_dict["docs_fallback"],
    }

    localized_actions = []
    for act in actions:
        aid = act["id"]
        template = act_dict.get(aid) or ACTION_LABELS["en"].get(aid) or aid
        localized_actions.append(
            {
                "id": aid,
                "label": template.format(**fmt_params),
                "kind": act.get("kind", "secondary"),
            }
        )

    return {
        "lang": clean_lang,
        "issue_code": issue_code,
        "title": entry["title"].format(**fmt_params),
        "severity": severity,
        "diagnosis": entry["diagnosis"].format(**fmt_params),
        "resolution_steps": [s.format(**fmt_params) for s in entry["steps"]],
        "auto_actions": localized_actions,
        "integrity_note": entry["note"].format(**fmt_params),
        "diagnostics": diagnostics,
    }
