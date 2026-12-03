/* ============================================================================
 * AZERO VoteChain – Local Multilingual AI Voting Help Desk Agent
 * ============================================================================
 * Supports English (en), Hindi (hi), Bengali (bn), Telugu (te), Tamil (ta),
 * and Marathi (mr) across live preflight checks, quick-topic troubleshooting,
 * backend AI diagnostics, and executable in-session recovery actions.
 */

(() => {
  'use strict';

  const UI_PACK = {
    en: {
      eyebrow: 'LOCAL AI SUPPORT AGENT',
      title: 'Voter AI Help Desk',
      subtitle: 'Diagnoses and resolves verification, camera, GPS, credential, ballot, and receipt problems live.',
      scanBtn: 'Auto-Diagnose',
      askBtn: 'Ask AI',
      fabLabel: 'AI Help Desk',
      placeholder: 'Describe any voting problem (e.g. GPS blocked, camera denied, DOB mismatch)...',
      stepLabel: 'Step',
      electionLabel: 'Election',
      ocrLabel: 'OCR',
      livenessLabel: 'Liveness',
      gpsLabel: 'GPS',
      statusOk: 'OK',
      statusPending: 'Pending',
      badgeBlocked: 'BLOCKED',
      badgeWarn: 'NEEDS FIX',
      badgeReady: 'READY / GUIDE',
      badgeResolved: 'AI RESOLVED',
      badgeNotice: 'ACTION NOTICE',
      welcomeTitle: 'AI Voting Help Desk Online',
      welcomeDiag: 'I inspect your live verification checks, MongoDB lookup status, camera/GPS readiness, credential nullifier, and receipt state—and execute fixes directly.',
      welcomeStep: 'Choose any language above, tap an issue chip, or describe your problem below.',
      welcomeNote: 'Integrity guard active: Help Desk never bypasses 1-person-1-vote, Admin/Auditor OTP auth, or ballot anonymity.',
      welcomeBtn: 'Scan My Current Voting Step',
      autoBubble: 'Auto-diagnose current voting session',
      offlineTitle: 'Offline System Check Guidance',
      offlineDiag: 'Unable to reach backend diagnostic API right now. Use automatic recovery actions below.',
      actionFail: 'Could not apply action automatically.',
      topics: [
        { id: 'auto', label: 'Auto-Diagnose', query: '' },
        { id: 'id_missing', label: 'ID Not Found', query: 'voter id not found in registry' },
        { id: 'doc_mismatch', label: 'Name / DOB Mismatch', query: 'name or dob mismatch' },
        { id: 'ocr', label: 'OCR Scan Issue', query: 'ocr scan upload stuck' },
        { id: 'camera', label: 'Camera Blocked', query: 'camera permission denied liveness' },
        { id: 'gps', label: 'GPS Out of Zone', query: 'gps geofence out of zone distance' },
        { id: 'cred_dup', label: 'Credential Duplicate', query: 'duplicate credential already issued' },
        { id: 'ballot_dup', label: 'Ballot Rejected', query: 'double vote nullifier ballot rejected' },
        { id: 'salt', label: 'Masking / Salt', query: 'blinding salt ballot mask digest' },
        { id: 'receipt', label: 'Verify Receipt', query: 'verify my ballot receipt privacy' },
        { id: 'paused', label: 'Election Paused/Ended', query: 'election paused or concluded' },
        { id: 'a11y', label: 'Language / Larger Text', query: 'switch language or larger readable text' },
      ],
      actionsDone: {
        run_diagnostics: 'Live voting session diagnostics refreshed.',
        fix_voter_id_format: 'Formatted Voter ID to {voter_id}.',
        sync_profile_fields: 'Synced {name} ({voter_id}) from MongoDB & completed OCR.',
        run_missing_checks: 'Completed all pending Step 1 checks (OCR, Liveness, GPS).',
        use_sandbox_liveness: 'Completed simulated biometric liveness check without webcam permissions.',
        recalibrate_gps: 'GPS geofence locked back inside your authorized constituency.',
        verify_and_proceed: 'Verified {name} against MongoDB and advanced to Step 2.',
        regenerate_salt: 'Generated a fresh 128-bit random blinding salt.',
        jump_to_step3: 'Opened Step 3 (Select Candidate & Mask Ballot).',
        switch_eligible_profile: 'Loaded eligible profile: {name} ({voter_id}, {seat}).',
        reset_voter_session: 'Voter session reset cleanly to Step 1.',
        verify_receipt_explorer: 'Opened Module 03 (Auditor Explorer) with your receipt hash.',
        view_seat_results: 'Opened Module 05 (Seat Results & Live Margins).',
        enable_readable_mode: 'Enabled Large & Spacious High-Readability layout.',
        open_customizer_text: 'Opened UI & Text Customizer Studio.',
      },
    },
    hi: {
      eyebrow: 'लोकल AI सहायता एजेंट',
      title: 'मतदाता AI सहायता डेस्क',
      subtitle: 'सत्यापन, कैमरा, GPS, क्रेडेंशियल, मतपत्र और रसीद से जुड़ी समस्याओं का तुरंत समाधान करता है।',
      scanBtn: 'स्वतः जांचें',
      askBtn: 'AI से पूछें',
      fabLabel: 'AI सहायता',
      placeholder: 'कोई भी मतदान समस्या लिखें (जैसे GPS ब्लॉक, कैमरा बंद, जन्म तिथि बेमेल)...',
      stepLabel: 'चरण',
      electionLabel: 'चुनाव',
      ocrLabel: 'OCR',
      livenessLabel: 'लाइवनेस',
      gpsLabel: 'GPS',
      statusOk: 'सही',
      statusPending: 'लंबित',
      badgeBlocked: 'अवरुद्ध',
      badgeWarn: 'सुधार आवश्यक',
      badgeReady: 'तैयार / मार्गदर्शन',
      badgeResolved: 'AI द्वारा हल',
      badgeNotice: 'सूचना',
      welcomeTitle: 'AI मतदान सहायता डेस्क सक्रिय है',
      welcomeDiag: 'मैं आपकी लाइव सत्यापन जांच, MongoDB स्थिति, कैमरा/GPS, क्रेडेंशियल और रसीद की जांच कर तुरंत समाधान लागू कर सकता हूँ।',
      welcomeStep: 'ऊपर अपनी भाषा चुनें, किसी समस्या चिप पर क्लिक करें या नीचे अपना प्रश्न लिखें।',
      welcomeNote: 'सुरक्षा नियम सक्रिय: सहायता डेस्क कभी भी 1-व्यक्ति-1-वोट, OTP प्रमाणीकरण या मतदाता गोपनीयता को बायपास नहीं करता।',
      welcomeBtn: 'मेरा वर्तमान मतदान चरण जांचें',
      autoBubble: 'वर्तमान मतदान सत्र की स्वतः जांच करें',
      offlineTitle: 'ऑफ़लाइन सिस्टम जांच सहायता',
      offlineDiag: 'बैकएंड से संपर्क नहीं हो पा रहा है। नीचे दिए त्वरित सुधार बटन उपयोग करें।',
      actionFail: 'स्वचालित कार्रवाई पूरी नहीं हो सकी।',
      topics: [
        { id: 'auto', label: 'स्वतः जांचें', query: '' },
        { id: 'id_missing', label: 'आईडी नहीं मिली', query: 'voter id not found in registry' },
        { id: 'doc_mismatch', label: 'नाम / जन्मतिथि बेमेल', query: 'name or dob mismatch' },
        { id: 'ocr', label: 'OCR स्कैन समस्या', query: 'ocr scan upload stuck' },
        { id: 'camera', label: 'कैमरा अवरुद्ध', query: 'camera permission denied liveness' },
        { id: 'gps', label: 'GPS क्षेत्र से बाहर', query: 'gps geofence out of zone distance' },
        { id: 'cred_dup', label: 'डुप्लीकेट क्रेडेंशियल', query: 'duplicate credential already issued' },
        { id: 'ballot_dup', label: 'मतपत्र अस्वीकृत', query: 'double vote nullifier ballot rejected' },
        { id: 'salt', label: 'मास्किंग / सॉल्ट', query: 'blinding salt ballot mask digest' },
        { id: 'receipt', label: 'रसीद सत्यापित करें', query: 'verify my ballot receipt privacy' },
        { id: 'paused', label: 'चुनाव रुका / समाप्त', query: 'election paused or concluded' },
        { id: 'a11y', label: 'भाषा / बड़ा टेक्स्ट', query: 'switch language or larger readable text' },
      ],
      actionsDone: {
        run_diagnostics: 'लाइव मतदान सत्र जांच ताज़ा कर दी गई है।',
        fix_voter_id_format: 'मतदाता आईडी को {voter_id} में ठीक कर दिया गया।',
        sync_profile_fields: 'MongoDB से {name} ({voter_id}) सिंक कर OCR पूरा किया गया।',
        run_missing_checks: 'चरण 1 की सभी लंबित जांचें (OCR, लाइवनेस, GPS) पूरी कर दी गईं।',
        use_sandbox_liveness: 'वेबकैम अनुमति के बिना सिम्युलेटेड बायोमेट्रिक लाइवनेस जांच पूरी हुई।',
        recalibrate_gps: 'GPS निर्देशांक वापस अधिकृत निर्वाचन क्षेत्र में लॉक कर दिए गए।',
        verify_and_proceed: '{name} MongoDB से सत्यापित होकर चरण 2 पर आगे बढ़ गए।',
        regenerate_salt: 'नया 128-बिट रैंडम ब्लाइंडिंग सॉल्ट तैयार किया गया।',
        jump_to_step3: 'चरण 3 (उम्मीदवार चुनें व मतपत्र मास्क करें) खोला गया।',
        switch_eligible_profile: 'पात्र प्रोफ़ाइल लोड हुई: {name} ({voter_id}, {seat})।',
        reset_voter_session: 'मतदाता सत्र साफ रूप से चरण 1 पर रीसेट किया गया।',
        verify_receipt_explorer: 'आपकी रसीद हैश के साथ मॉड्यूल 03 (ऑडिटर एक्सप्लोरर) खोला गया।',
        view_seat_results: 'मॉड्यूल 05 (सीट परिणाम और लाइव अंतर) खोला गया।',
        enable_readable_mode: 'बड़ा और स्पष्ट पठनीयता लेआउट सक्रिय किया गया।',
        open_customizer_text: 'UI और टेक्स्ट कस्टमाइज़र स्टूडियो खोला गया।',
      },
    },
    bn: {
      eyebrow: 'লোকাল AI সহায়তা এজেন্ট',
      title: 'ভোটার AI হেল্প ডেস্ক',
      subtitle: 'যাচাইকরণ, ক্যামেরা, GPS, ক্রেডেনশিয়াল, ব্যালট এবং রসিদের সমস্যা সরাসরি শনাক্ত ও সমাধান করে।',
      scanBtn: 'স্বয়ংক্রিয় পরীক্ষা',
      askBtn: 'AI-কে জিজ্ঞাসা করুন',
      fabLabel: 'AI হেল্প ডেস্ক',
      placeholder: 'ভোটদানের যেকোনো সমস্যা লিখুন (যেমন GPS ব্লক, ক্যামেরা বন্ধ, জন্ম তারিখ অমিল)...',
      stepLabel: 'ধাপ',
      electionLabel: 'নির্বাচন',
      ocrLabel: 'OCR',
      livenessLabel: 'লাইভনেস',
      gpsLabel: 'GPS',
      statusOk: 'সঠিক',
      statusPending: 'বাকি',
      badgeBlocked: 'বাতিল / ব্লক',
      badgeWarn: 'সংশোধন প্রয়োজন',
      badgeReady: 'প্রস্তুত / নির্দেশিকা',
      badgeResolved: 'AI সমাধান সম্পন্ন',
      badgeNotice: 'বিজ্ঞপ্তি',
      welcomeTitle: 'AI ভোটিং হেল্প ডেস্ক সক্রিয় আছে',
      welcomeDiag: 'আমি আপনার লাইভ যাচাই পরীক্ষা, MongoDB অবস্থা, ক্যামেরা/GPS, ক্রেডেনশিয়াল এবং রসিদ পরীক্ষা করে সরাসরি সমাধান চালাতে পারি।',
      welcomeStep: 'উপর থেকে আপনার ভাষা বেছে নিন, সমস্যার চিপে ক্লিক করুন অথবা নিচে লিখুন।',
      welcomeNote: 'নিরাপত্তা নীতি সক্রিয়: হেল্প ডেস্ক কখনোই ১-ব্যক্তি-১-ভোট, OTP লগইন বা ব্যালট গোপনীয়তা অতিক্রম করে না।',
      welcomeBtn: 'আমার বর্তমান ভোটের ধাপ পরীক্ষা করুন',
      autoBubble: 'বর্তমান ভোটিং সেশন স্বয়ংক্রিয়ভাবে পরীক্ষা করুন',
      offlineTitle: 'অফলাইন সিস্টেম সহায়তা',
      offlineDiag: 'ব্যাকএন্ডের সাথে সংযোগ পাওয়া যাচ্ছে না। নিচের দ্রুত সমাধান বোতামগুলো ব্যবহার করুন।',
      actionFail: 'স্বয়ংক্রিয় সমাধান চালানো যায়নি।',
      topics: [
        { id: 'auto', label: 'স্বয়ংক্রিয় পরীক্ষা', query: '' },
        { id: 'id_missing', label: 'আইডি পাওয়া যায়নি', query: 'voter id not found in registry' },
        { id: 'doc_mismatch', label: 'নাম / জন্মতারিখ অমিল', query: 'name or dob mismatch' },
        { id: 'ocr', label: 'OCR স্ক্যান সমস্যা', query: 'ocr scan upload stuck' },
        { id: 'camera', label: 'ক্যামেরা ব্লক হয়েছে', query: 'camera permission denied liveness' },
        { id: 'gps', label: 'GPS এলাকার বাইরে', query: 'gps geofence out of zone distance' },
        { id: 'cred_dup', label: 'ডুপ্লিকেট ক্রেডেনশিয়াল', query: 'duplicate credential already issued' },
        { id: 'ballot_dup', label: 'ব্যালট বাতিল', query: 'double vote nullifier ballot rejected' },
        { id: 'salt', label: 'মাস্কিং / সল্ট', query: 'blinding salt ballot mask digest' },
        { id: 'receipt', label: 'রসিদ যাচাই', query: 'verify my ballot receipt privacy' },
        { id: 'paused', label: 'নির্বাচন স্থগিত / সমাপ্ত', query: 'election paused or concluded' },
        { id: 'a11y', label: 'ভাষা / বড় লেখা', query: 'switch language or larger readable text' },
      ],
      actionsDone: {
        run_diagnostics: 'লাইভ ভোটিং সেশন পরীক্ষা রিফ্রেশ হয়েছে।',
        fix_voter_id_format: 'ভোটার আইডি {voter_id}-এ ঠিক করা হয়েছে।',
        sync_profile_fields: 'MongoDB থেকে {name} ({voter_id}) মিলিয়ে OCR সম্পন্ন হয়েছে।',
        run_missing_checks: 'ধাপ ১-এর সব বাকি পরীক্ষা (OCR, লাইভনেস, GPS) সম্পন্ন হয়েছে।',
        use_sandbox_liveness: 'ওয়েবক্যাম ছাড়াই সিমুলেটেড বায়োমেট্রিক লাইভনেস পরীক্ষা সম্পন্ন হয়েছে।',
        recalibrate_gps: 'অনুমোদিত নির্বাচনী এলাকায় GPS পুনরায় লক করা হয়েছে।',
        verify_and_proceed: '{name} MongoDB-তে যাচাই হয়ে ধাপ ২-এ পৌঁছেছেন।',
        regenerate_salt: 'নতুন ১২৮-বিট র‍্যান্ডম ব্লাইন্ডিং সল্ট তৈরি হয়েছে।',
        jump_to_step3: 'ধাপ ৩ (প্রার্থী নির্বাচন ও মাস্কড ব্যালট) খোলা হয়েছে।',
        switch_eligible_profile: 'যোগ্য প্রোফাইল লোড হয়েছে: {name} ({voter_id}, {seat})।',
        reset_voter_session: 'ভোটার সেশন ধাপ ১-এ রিসেট করা হয়েছে।',
        verify_receipt_explorer: 'আপনার রসিদ হ্যাশসহ মডিউল ০৩ (অডিটর এক্সপ্লোরার) খোলা হয়েছে।',
        view_seat_results: 'মডিউল ০৫ (আসন ফলাফল ও লাইভ ব্যবধান) খোলা হয়েছে।',
        enable_readable_mode: 'বড় ও স্পষ্ট পঠনযোগ্যতা লেআউট চালু হয়েছে।',
        open_customizer_text: 'UI ও টেক্সট কাস্টমাইজার স্টুডিও খোলা হয়েছে।',
      },
    },
    te: {
      eyebrow: 'లోకల్ AI సహాయ ఏజెంట్',
      title: 'ఓటర్ AI హెల్ప్ డెస్క్',
      subtitle: 'ధృవీకరణ, కెమెరా, GPS, క్రెడెన్షియల్, బ్యాలెట్ మరియు రసీదు సమస్యలను తక్షణమే గుర్తించి పరిష్కరిస్తుంది.',
      scanBtn: 'స్వయంచాలక తనిఖీ',
      askBtn: 'AIని అడగండి',
      fabLabel: 'AI హెల్ప్ డెస్క్',
      placeholder: 'మీ ఓటింగ్ సమస్యను వివరించండి (ఉదా: GPS బ్లాక్, కెమెరా సమస్య, తేదీ తేడా)...',
      stepLabel: 'దశ',
      electionLabel: 'ఎన్నిక',
      ocrLabel: 'OCR',
      livenessLabel: 'లైవ్‌నెస్',
      gpsLabel: 'GPS',
      statusOk: 'సరిగ్గా ఉంది',
      statusPending: 'పెండింగ్',
      badgeBlocked: 'నిరోధించబడింది',
      badgeWarn: 'సరిచేయాలి',
      badgeReady: 'సిద్ధం / మార్గదర్శి',
      badgeResolved: 'AI పరిష్కరించింది',
      badgeNotice: 'సూచన',
      welcomeTitle: 'AI ఓటింగ్ హెల్ప్ డెస్క్ ఆన్‌లైన్‌లో ఉంది',
      welcomeDiag: 'నేను మీ లైవ్ ధృవీకరణలు, MongoDB స్థితి, కెమెరా/GPS, క్రెడెన్షియల్ మరియు రసీదు స్థితిని తనిఖీ చేసి నేరుగా పరిష్కారాలను అమలు చేస్తాను.',
      welcomeStep: 'పైన మీ భాషను ఎంచుకోండి, సమస్య చిప్ నొక్కండి లేదా కింద మీ ప్రశ్న టైప్ చేయండి.',
      welcomeNote: 'భద్రతా రక్షణ: హెల్ప్ డెస్క్ 1-వ్యక్తి-1-ఓటు, OTP లాగిన్ లేదా బ్యాలెట్ గోప్యతను ఎప్పుడూ ఉల్లంఘించదు.',
      welcomeBtn: 'నా ప్రస్తుత ఓటింగ్ దశను స్కాన్ చేయండి',
      autoBubble: 'ప్రస్తుత ఓటింగ్ సెషన్‌ను స్వయంచాలకంగా తనిఖీ చేయండి',
      offlineTitle: 'ఆఫ్‌లైన్ సిస్టమ్ తనిఖీ సహాయం',
      offlineDiag: 'బ్యాకెండ్ సర్వర్‌కు కనెక్ట్ కాలేదు. కింది త్వరిత పరిష్కార బటన్లు ఉపయోగించండి.',
      actionFail: 'ఆటోమేటిక్ చర్యను అమలు చేయలేకపోయాము.',
      topics: [
        { id: 'auto', label: 'స్వయంచాలక తనిఖీ', query: '' },
        { id: 'id_missing', label: 'ID కనుగొనబడలేదు', query: 'voter id not found in registry' },
        { id: 'doc_mismatch', label: 'పేరు / తేదీ సరిపోలలేదు', query: 'name or dob mismatch' },
        { id: 'ocr', label: 'OCR స్కాన్ సమస్య', query: 'ocr scan upload stuck' },
        { id: 'camera', label: 'కెమెరా బ్లాక్ అయింది', query: 'camera permission denied liveness' },
        { id: 'gps', label: 'GPS ప్రాంతం వెలుపల', query: 'gps geofence out of zone distance' },
        { id: 'cred_dup', label: 'డూప్లికేట్ క్రెడెన్షియల్', query: 'duplicate credential already issued' },
        { id: 'ballot_dup', label: 'బ్యాలెట్ తిరస్కరణ', query: 'double vote nullifier ballot rejected' },
        { id: 'salt', label: 'మాస్కింగ్ / సాల్ట్', query: 'blinding salt ballot mask digest' },
        { id: 'receipt', label: 'రసీదు తనిఖీ', query: 'verify my ballot receipt privacy' },
        { id: 'paused', label: 'ఎన్నిక నిలిపివేత / ముగింపు', query: 'election paused or concluded' },
        { id: 'a11y', label: 'భాష / పెద్ద అక్షరాలు', query: 'switch language or larger readable text' },
      ],
      actionsDone: {
        run_diagnostics: 'లైవ్ ఓటింగ్ సెషన్ తనిఖీలు తాజాగా నవీకరించబడ్డాయి.',
        fix_voter_id_format: 'ఓటర్ ID {voter_id}గా సరిదిద్దబడింది.',
        sync_profile_fields: 'MongoDB నుండి {name} ({voter_id}) సింక్ చేసి OCR పూర్తి చేశాము.',
        run_missing_checks: 'దశ 1 పెండింగ్ తనిఖీలు (OCR, లైవ్‌నెస్, GPS) పూర్తయ్యాయి.',
        use_sandbox_liveness: 'వెబ్‌క్యామ్ అనుమతి లేకుండా సిమ్యులేటెడ్ లైవ్‌నెస్ తనిఖీ పూర్తయింది.',
        recalibrate_gps: 'అధికృత నియోజకవర్గ పరిధిలోకి GPS తిరిగి లాక్ చేయబడింది.',
        verify_and_proceed: '{name} MongoDBలో ధృవీకరించబడి దశ 2కు వెళ్లారు.',
        regenerate_salt: 'కొత్త 128-బిట్ యాదృచ్ఛిక బ్లైండింగ్ సాల్ట్ రూపొందించబడింది.',
        jump_to_step3: 'దశ 3 (అభ్యర్థి ఎంపిక & మాస్క్డ్ బ్యాలెట్) తెరవబడింది.',
        switch_eligible_profile: 'అర్హత ఉన్న ప్రొఫైల్ లోడ్ అయింది: {name} ({voter_id}, {seat}).',
        reset_voter_session: 'ఓటర్ సెషన్ దశ 1కు రీసెట్ చేయబడింది.',
        verify_receipt_explorer: 'మీ రసీదు హ్యాష్‌తో మాడ్యూల్ 03 (ఆడిటర్ ఎక్స్‌ప్లోరర్) తెరవబడింది.',
        view_seat_results: 'మాడ్యూల్ 05 (సీటు ఫలితాలు & ఆధిక్యం) తెరవబడింది.',
        enable_readable_mode: 'పెద్ద & స్పష్టమైన పఠన లేఅవుట్ ఆన్ చేయబడింది.',
        open_customizer_text: 'UI & టెక్స్ట్ కస్టమైజర్ స్టూడియో తెరవబడింది.',
      },
    },
    ta: {
      eyebrow: 'உள்ளூர் AI உதவி முகவர்',
      title: 'வாக்காளர் AI உதவி மையம்',
      subtitle: 'சரிபார்ப்பு, கேமரா, GPS, சான்று, வாக்குச்சீட்டு மற்றும் ரசீது சிக்கல்களை நேரடியாகக் கண்டறிந்து தீர்க்கிறது.',
      scanBtn: 'தானியங்கு ஆய்வு',
      askBtn: 'AI-ஐக் கேள்',
      fabLabel: 'AI உதவி',
      placeholder: 'எந்த வாக்களிப்பு சிக்கலையும் எழுதுங்கள் (எ.கா. GPS தடை, கேமரா, பிறந்த தேதி)...',
      stepLabel: 'படி',
      electionLabel: 'தேர்தல்',
      ocrLabel: 'OCR',
      livenessLabel: 'நேரலை',
      gpsLabel: 'GPS',
      statusOk: 'சரி',
      statusPending: 'நிலுவை',
      badgeBlocked: 'தடுக்கப்பட்டது',
      badgeWarn: 'சரிசெய்ய வேண்டும்',
      badgeReady: 'தயார் / வழிகாட்டி',
      badgeResolved: 'AI தீர்த்தது',
      badgeNotice: 'அறிவிப்பு',
      welcomeTitle: 'AI வாக்காளர் உதவி மையம் தயாராக உள்ளது',
      welcomeDiag: 'உங்கள் நேரலை சோதனைகள், MongoDB நிலை, கேமரா/GPS, சான்று மற்றும் ரசீது நிலையை ஆய்வு செய்து உடனடித் தீர்வுகளை செயல்படுத்துவேன்.',
      welcomeStep: 'மேலே மொழியைத் தேர்ந்தெடுக்கவும், சிக்கல் பட்டனை அழுத்தவும் அல்லது கீழே கேட்கவும்.',
      welcomeNote: 'நேர்மை பாதுகாப்பு: உதவி மையம் 1-நபர்-1-வாக்கு, OTP உள்நுழைவு அல்லது ரகசியத்தன்மையை மீறாது.',
      welcomeBtn: 'என் தற்போதைய வாக்களிப்பு நிலையை ஆய்வு செய்',
      autoBubble: 'தற்போதைய வாக்களிப்பு அமர்வை தானாக ஆய்வு செய்',
      offlineTitle: 'ஆஃப்லைன் சரிபார்ப்பு உதவி',
      offlineDiag: 'பின்தள சேவையை அணுக முடியவில்லை. கீழே உள்ள மீட்பு பொத்தான்களைப் பயன்படுத்தவும்.',
      actionFail: 'தானியங்கு செயலை இயக்க முடியவில்லை.',
      topics: [
        { id: 'auto', label: 'தானியங்கு ஆய்வு', query: '' },
        { id: 'id_missing', label: 'ID கிடைக்கவில்லை', query: 'voter id not found in registry' },
        { id: 'doc_mismatch', label: 'பெயர் / தேதி முரண்', query: 'name or dob mismatch' },
        { id: 'ocr', label: 'OCR ஸ்கேன் சிக்கல்', query: 'ocr scan upload stuck' },
        { id: 'camera', label: 'கேமரா தடை', query: 'camera permission denied liveness' },
        { id: 'gps', label: 'GPS எல்லைக்கு வெளியே', query: 'gps geofence out of zone distance' },
        { id: 'cred_dup', label: 'நகல் சான்று', query: 'duplicate credential already issued' },
        { id: 'ballot_dup', label: 'வாக்குச்சீட்டு நிராகரிப்பு', query: 'double vote nullifier ballot rejected' },
        { id: 'salt', label: 'மறைப்பு / சால்ட்', query: 'blinding salt ballot mask digest' },
        { id: 'receipt', label: 'ரசீது சரிபார்', query: 'verify my ballot receipt privacy' },
        { id: 'paused', label: 'தேர்தல் நிறுத்தம் / முடிவு', query: 'election paused or concluded' },
        { id: 'a11y', label: 'மொழி / பெரிய எழுத்து', query: 'switch language or larger readable text' },
      ],
      actionsDone: {
        run_diagnostics: 'நேரலை வாக்களிப்பு அமர்வு ஆய்வு புதுப்பிக்கப்பட்டது.',
        fix_voter_id_format: 'வாக்காளர் ID {voter_id} என சரிசெய்யப்பட்டது.',
        sync_profile_fields: 'MongoDB-யிலிருந்து {name} ({voter_id}) ஒத்திசைக்கப்பட்டு OCR முடிந்தது.',
        run_missing_checks: 'படி 1-ல் விடுபட்ட அனைத்து சோதனைகளும் (OCR, நேரலை, GPS) முடிந்தன.',
        use_sandbox_liveness: 'கேமரா அனுமதி இன்றி உருவகப்படுத்தப்பட்ட நேரலை சோதனை முடிந்தது.',
        recalibrate_gps: 'உங்கள் தொகுதி எல்லைக்குள் GPS மீண்டும் பூட்டப்பட்டது.',
        verify_and_proceed: '{name} MongoDB-ல் உறுதிசெய்யப்பட்டு படி 2-க்குச் சென்றார்.',
        regenerate_salt: 'புதிய 128-பிட் பிளைண்டிங் சால்ட் உருவாக்கப்பட்டது.',
        jump_to_step3: 'படி 3 (வேட்பாளர் தேர்வு & மறைக்கப்பட்ட வாக்குச்சீட்டு) திறக்கப்பட்டது.',
        switch_eligible_profile: 'தகுதி சுயவிவரம் ஏற்றப்பட்டது: {name} ({voter_id}, {seat}).',
        reset_voter_session: 'வாக்காளர் அமர்வு படி 1-க்கு மீட்டமைக்கப்பட்டது.',
        verify_receipt_explorer: 'உங்கள் ரசீது ஹாஷுடன் பகுதி 03 திறக்கப்பட்டது.',
        view_seat_results: 'பகுதி 05 (தொகுதி முடிவுகள்) திறக்கப்பட்டது.',
        enable_readable_mode: 'பெரிய மற்றும் தெளிவான வாசிப்பு வடிவம் இயக்கப்பட்டது.',
        open_customizer_text: 'UI & உரை தனிப்பயனாக்க ஸ்டுடியோ திறக்கப்பட்டது.',
      },
    },
    mr: {
      eyebrow: 'स्थानिक AI मदत एजंट',
      title: 'मतदार AI मदत डेस्क',
      subtitle: 'पडताळणी, कॅमेरा, GPS, क्रेडेंशियल, मतपत्रिका आणि पावतीच्या समस्या थेट ओळखून सोडवतो.',
      scanBtn: 'स्वयंचलित तपासणी',
      askBtn: 'AI ला विचारा',
      fabLabel: 'AI मदत डेस्क',
      placeholder: 'कोणतीही मतदान समस्या लिहा (उदा. GPS अडवले, कॅमेरा बंद, जन्मतारीख)...',
      stepLabel: 'पायरी',
      electionLabel: 'निवडणूक',
      ocrLabel: 'OCR',
      livenessLabel: 'लाईव्हनेस',
      gpsLabel: 'GPS',
      statusOk: 'योग्य',
      statusPending: 'बाकी',
      badgeBlocked: 'अवरोधित',
      badgeWarn: 'दुरुस्ती हवी',
      badgeReady: 'तयार / मार्गदर्शन',
      badgeResolved: 'AI ने सोडवले',
      badgeNotice: 'सूचना',
      welcomeTitle: 'AI मतदान मदत डेस्क कार्यरत आहे',
      welcomeDiag: 'मी तुमच्या लाइव्ह तपासण्या, MongoDB नोंद, कॅमेरा/GPS, क्रेडेंशियल आणि पावतीची स्थिती तपासून थेट उपाय लागू करतो.',
      welcomeStep: 'वर भाषा निवडा, समस्येच्या चिपवर क्लिक करा किंवा खाली प्रश्न लिहा.',
      welcomeNote: 'सुरक्षा नियम लागू: मदत डेस्क कधीही १-व्यक्ती-१-मत, OTP लॉगिन किंवा गोपनीयता ओलांडत नाही.',
      welcomeBtn: 'माझी सध्याची मतदान पायरी तपासा',
      autoBubble: 'सध्याचे मतदान सत्र स्वयंचलित तपासा',
      offlineTitle: 'ऑफलाइन सिस्टीम तपासणी मदत',
      offlineDiag: 'बॅकएंडशी संपर्क होत नाही. खालील थेट उपाय बटणे वापरा.',
      actionFail: 'स्वयंचलित कृती पूर्ण होऊ शकली नाही.',
      topics: [
        { id: 'auto', label: 'स्वयंचलित तपासणी', query: '' },
        { id: 'id_missing', label: 'आयडी सापडला नाही', query: 'voter id not found in registry' },
        { id: 'doc_mismatch', label: 'नाव / तारीख जुळत नाही', query: 'name or dob mismatch' },
        { id: 'ocr', label: 'OCR स्कॅन समस्या', query: 'ocr scan upload stuck' },
        { id: 'camera', label: 'कॅमेरा अडवला', query: 'camera permission denied liveness' },
        { id: 'gps', label: 'GPS क्षेत्राबाहेर', query: 'gps geofence out of zone distance' },
        { id: 'cred_dup', label: 'डुप्लिकेट क्रेडेंशियल', query: 'duplicate credential already issued' },
        { id: 'ballot_dup', label: 'मतपत्रिका नाकारली', query: 'double vote nullifier ballot rejected' },
        { id: 'salt', label: 'मास्किंग / सॉल्ट', query: 'blinding salt ballot mask digest' },
        { id: 'receipt', label: 'पावती तपासा', query: 'verify my ballot receipt privacy' },
        { id: 'paused', label: 'निवडणूक थांबली / संपली', query: 'election paused or concluded' },
        { id: 'a11y', label: 'भाषा / मोठा मजकूर', query: 'switch language or larger readable text' },
      ],
      actionsDone: {
        run_diagnostics: 'लाइव्ह मतदान सत्र तपासणी अद्ययावत झाली.',
        fix_voter_id_format: 'मतदार आयडी {voter_id} मध्ये दुरुस्त केला.',
        sync_profile_fields: 'MongoDB मधून {name} ({voter_id}) जुळवून OCR पूर्ण केले.',
        run_missing_checks: 'पायरी १ मधील राहिलेल्या सर्व तपासण्या (OCR, लाईव्हनेस, GPS) पूर्ण झाल्या.',
        use_sandbox_liveness: 'वेबकॅम परवानगीशिवाय सिम्युलेटेड लाईव्हनेस तपासणी पूर्ण झाली.',
        recalibrate_gps: 'अधिकृत मतदारसंघात GPS निर्देशांक पुन्हा लॉक केले.',
        verify_and_proceed: '{name} MongoDB मध्ये पडताळून पायरी २ वर पुढे गेले.',
        regenerate_salt: 'नवीन १२८-बिट रँडम ब्लाइंडिंग सॉल्ट तयार केला.',
        jump_to_step3: 'पायरी ३ (उमेदवार निवड व मास्क्ड मतपत्रिका) उघडली.',
        switch_eligible_profile: 'पात्र प्रोफाइल लोड झाले: {name} ({voter_id}, {seat}).',
        reset_voter_session: 'मतदार सत्र पायरी १ वर रीसेट केले.',
        verify_receipt_explorer: 'तुमच्या पावती हॅशसह मॉड्यूल ०३ (ऑडिटर एक्सप्लोरर) उघडले.',
        view_seat_results: 'मॉड्यूल ०५ (जागांचे निकाल व मताधिक्य) उघडले.',
        enable_readable_mode: 'मोठा आणि स्पष्ट वाचनीयता मोड चालू केला.',
        open_customizer_text: 'UI आणि मजकूर कस्टमायझर स्टुडिओ उघडला.',
      },
    },
  };

  const bridge = {
    getContext: () => ({ step: 1 }),
    executeAction: async () => ({ ok: false, message: 'Help Desk bridge not initialized.' }),
    translate: (k) => k,
    onToast: () => {},
  };

  let initialized = false;
  let activeLang = 'en';
  let lastError = '';
  let lastDiagRequest = null;

  function pack() {
    return UI_PACK[activeLang] || UI_PACK.en;
  }

  function applyHelpDeskChromeLanguage() {
    const p = pack();
    const headerEyebrow = document.querySelector('#helpDeskPanel .helpdesk-header .eyebrow');
    const headerTitle = document.querySelector('#helpDeskPanel .helpdesk-header h2');
    const headerSub = document.querySelector('#helpDeskPanel .helpdesk-sub');
    const scanBtn = document.getElementById('helpDeskScanBtn');
    const sendBtn = document.getElementById('helpDeskSendBtn');
    const inputEl = document.getElementById('helpDeskInput');
    const fabText = document.querySelector('#helpDeskFabBtn [data-i18n="helpDesk.fabLabel"]');

    // Respect Customizer text overrides for the 4 core portal languages if customized
    const pickText = (i18nKey, defaultPackVal) => {
      const custom = window.VoteChainCustomizer?.resolveText(i18nKey, activeLang);
      return custom || defaultPackVal;
    };

    if (headerEyebrow) headerEyebrow.textContent = pickText('helpDesk.eyebrow', p.eyebrow);
    if (headerTitle) headerTitle.textContent = pickText('helpDesk.title', p.title);
    if (headerSub) headerSub.textContent = pickText('helpDesk.subtitle', p.subtitle);
    if (scanBtn) scanBtn.textContent = pickText('helpDesk.scanBtn', p.scanBtn);
    if (sendBtn) sendBtn.textContent = pickText('helpDesk.askBtn', p.askBtn);
    if (fabText) fabText.textContent = pickText('helpDesk.fabLabel', p.fabLabel);
    if (inputEl) inputEl.placeholder = p.placeholder;

    document.querySelectorAll('#helpDeskLangBar .hd-lang-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.hdLang === activeLang);
    });

    renderPreflightBar();
    renderTopicChips();
  }

  function renderPreflightBar() {
    const bar = document.getElementById('helpDeskPreflightBar');
    if (!bar) return;
    const ctx = bridge.getContext();
    const p = pack();
    const pills = [
      { label: `${p.stepLabel} ${ctx.step || 1}/4`, cls: 'ok' },
      {
        label: `${p.electionLabel}: ${String(ctx.election_state || 'active').toUpperCase()}`,
        cls: ctx.election_state === 'active' ? 'ok' : 'err',
      },
      { label: `${p.ocrLabel}: ${ctx.ocr_verified ? p.statusOk : p.statusPending}`, cls: ctx.ocr_verified ? 'ok' : 'warn' },
      {
        label: `${p.livenessLabel}: ${ctx.liveness_verified ? p.statusOk : p.statusPending}`,
        cls: ctx.liveness_verified ? 'ok' : 'warn',
      },
      { label: `${p.gpsLabel}: ${ctx.gps_verified ? p.statusOk : p.statusPending}`, cls: ctx.gps_verified ? 'ok' : 'warn' },
    ];

    bar.innerHTML = '';
    pills.forEach((pill) => {
      const span = document.createElement('span');
      span.className = `hd-chip-status ${pill.cls}`;
      span.textContent = pill.label;
      bar.appendChild(span);
    });
  }

  function renderTopicChips() {
    const container = document.getElementById('helpDeskTopicChips');
    if (!container) return;
    const p = pack();

    container.innerHTML = '';
    p.topics.forEach((topic) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'hd-topic-btn';
      btn.textContent = topic.label;
      btn.addEventListener('click', () => {
        runDiagnostic(topic.query, {
          userBubble: topic.query ? topic.label : p.autoBubble,
          overrideError: topic.query ? '' : undefined,
        });
      });
      container.appendChild(btn);
    });
  }

  function formatActionMessage(actionId, result) {
    const p = pack();
    const template = p.actionsDone?.[actionId];
    if (!template) return result.message || '';
    const params = result.params || {};
    return template
      .replace('{voter_id}', params.voter_id || '')
      .replace('{name}', params.name || '')
      .replace('{seat}', params.seat || '');
  }

  function appendUserBubble(text) {
    const feed = document.getElementById('helpDeskMessages');
    if (!feed || !text) return;
    const el = document.createElement('div');
    el.className = 'hd-msg user';
    el.textContent = text;
    feed.appendChild(el);
    feed.scrollTop = feed.scrollHeight;
  }

  function appendAgentCard(report) {
    const feed = document.getElementById('helpDeskMessages');
    if (!feed) return;
    const p = pack();

    const card = document.createElement('div');
    card.className = 'hd-msg agent';

    const severityClass =
      report.severity === 'blocker'
        ? 'badge-rose'
        : report.severity === 'warning'
        ? 'badge-amber'
        : 'badge-emerald';
    const severityLabel =
      report.severity === 'blocker'
        ? p.badgeBlocked
        : report.severity === 'warning'
        ? p.badgeWarn
        : p.badgeReady;

    const head = document.createElement('div');
    head.className = 'hd-agent-head';
    const titleEl = document.createElement('strong');
    titleEl.textContent = report.title || '';
    const badgeEl = document.createElement('span');
    badgeEl.className = `badge ${severityClass}`;
    badgeEl.textContent = severityLabel;
    head.appendChild(titleEl);
    head.appendChild(badgeEl);

    const diagP = document.createElement('div');
    diagP.textContent = report.diagnosis || '';

    card.appendChild(head);
    card.appendChild(diagP);

    if (Array.isArray(report.resolution_steps) && report.resolution_steps.length > 0) {
      const ol = document.createElement('ol');
      ol.className = 'hd-agent-steps';
      report.resolution_steps.forEach((stepText) => {
        const li = document.createElement('li');
        li.textContent = stepText;
        ol.appendChild(li);
      });
      card.appendChild(ol);
    }

    if (Array.isArray(report.auto_actions) && report.auto_actions.length > 0) {
      const actionsRow = document.createElement('div');
      actionsRow.className = 'hd-agent-actions';
      report.auto_actions.forEach((act) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `btn btn-xs ${act.kind === 'primary' ? 'btn-primary' : 'btn-secondary'}`;
        btn.textContent = act.label;
        btn.addEventListener('click', async () => {
          btn.disabled = true;
          const result = await bridge.executeAction(act.id);
          renderPreflightBar();
          if (result && result.ok) {
            btn.textContent = `${act.label} ✓`;
            clearErrorState();
            appendSystemConfirmation(formatActionMessage(act.id, result));
          } else {
            btn.disabled = false;
            appendSystemConfirmation((result && result.message) || p.actionFail, true);
          }
        });
        actionsRow.appendChild(btn);
      });
      card.appendChild(actionsRow);
    }

    if (report.integrity_note) {
      const note = document.createElement('div');
      note.className = 'hd-integrity-note';
      note.textContent = report.integrity_note;
      card.appendChild(note);
    }

    feed.appendChild(card);
    feed.scrollTop = feed.scrollHeight;
  }

  function appendSystemConfirmation(message, isWarning = false) {
    const feed = document.getElementById('helpDeskMessages');
    if (!feed || !message) return;
    const p = pack();
    const card = document.createElement('div');
    card.className = 'hd-msg agent';
    const badge = document.createElement('span');
    badge.className = `badge ${isWarning ? 'badge-amber' : 'badge-emerald'}`;
    badge.textContent = isWarning ? p.badgeNotice : p.badgeResolved;
    const body = document.createElement('div');
    body.textContent = message;
    card.appendChild(badge);
    card.appendChild(body);
    feed.appendChild(card);
    feed.scrollTop = feed.scrollHeight;
  }

  async function runDiagnostic(query = '', options = {}) {
    renderPreflightBar();
    if (options.userBubble) {
      appendUserBubble(options.userBubble);
    }

    const ctx = bridge.getContext();
    const effectiveError = options.overrideError !== undefined ? options.overrideError : lastError;
    lastDiagRequest = { query: String(query || ''), overrideError: options.overrideError };

    const payload = {
      ...ctx,
      lang: activeLang,
      query: String(query || ''),
      last_error: effectiveError,
    };

    try {
      const resp = await fetch('/api/helpdesk/diagnose', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const report = await resp.json();
      appendAgentCard(report);
    } catch {
      const p = pack();
      appendAgentCard({
        issue_code: 'LOCAL_FALLBACK',
        title: p.offlineTitle,
        severity: 'warning',
        diagnosis: p.offlineDiag,
        resolution_steps: [],
        auto_actions: [
          {
            id: 'run_missing_checks',
            label: p.topics.find((t) => t.id === 'auto')?.label || 'Auto-Run Checks',
            kind: 'primary',
          },
        ],
        integrity_note: p.welcomeNote,
      });
    }
  }

  function renderWelcomeCard(replaceFeed = false) {
    const feed = document.getElementById('helpDeskMessages');
    if (!feed) return;
    if (replaceFeed) feed.innerHTML = '';
    if (feed.childElementCount > 0) return;

    const p = pack();
    appendAgentCard({
      issue_code: 'WELCOME',
      title: p.welcomeTitle,
      severity: 'info',
      diagnosis: p.welcomeDiag,
      resolution_steps: [p.welcomeStep],
      auto_actions: [{ id: 'run_diagnostics', label: p.welcomeBtn, kind: 'primary' }],
      integrity_note: p.welcomeNote,
    });
  }

  function setHelpDeskLanguage(newLang, rerenderActive = true) {
    activeLang = UI_PACK[newLang] ? newLang : 'en';
    applyHelpDeskChromeLanguage();
    if (!rerenderActive) return;

    const panelOpen = !document.getElementById('helpDeskPanel')?.classList.contains('hidden');
    if (!panelOpen) return;

    const feed = document.getElementById('helpDeskMessages');
    if (lastDiagRequest) {
      runDiagnostic(lastDiagRequest.query, { overrideError: lastDiagRequest.overrideError });
    } else if (feed) {
      renderWelcomeCard(true);
    }
  }

  function openPanel(initialQuery = null, userLabel = null) {
    const panel = document.getElementById('helpDeskPanel');
    if (!panel) return;
    panel.classList.remove('hidden');
    applyHelpDeskChromeLanguage();
    renderWelcomeCard(false);

    if (initialQuery !== null) {
      runDiagnostic(initialQuery, { userBubble: userLabel || undefined });
    } else if (lastError) {
      runDiagnostic('', { userBubble: `${lastError}` });
    }
  }

  function closePanel() {
    document.getElementById('helpDeskPanel')?.classList.add('hidden');
  }

  function clearErrorState() {
    lastError = '';
    document.getElementById('helpDeskFabAlert')?.classList.add('hidden');
    renderPreflightBar();
  }

  function bindEvents() {
    document.getElementById('helpDeskFabBtn')?.addEventListener('click', () => {
      const panel = document.getElementById('helpDeskPanel');
      if (panel?.classList.contains('hidden')) {
        openPanel(lastError ? '' : null);
      } else {
        closePanel();
      }
    });

    document.getElementById('voterOpenHelpDeskBtn')?.addEventListener('click', () => {
      openPanel('');
    });

    document.getElementById('closeHelpDeskBtn')?.addEventListener('click', closePanel);

    document.getElementById('helpDeskScanBtn')?.addEventListener('click', () => {
      runDiagnostic('', { userBubble: pack().autoBubble });
    });

    document.querySelectorAll('#helpDeskLangBar .hd-lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        setHelpDeskLanguage(btn.dataset.hdLang, true);
      });
    });

    document.getElementById('helpDeskForm')?.addEventListener('submit', (e) => {
      e.preventDefault();
      const inp = document.getElementById('helpDeskInput');
      const text = inp?.value.trim() || '';
      if (!text) {
        runDiagnostic('', { userBubble: pack().autoBubble });
        return;
      }
      inp.value = '';
      runDiagnostic(text, { userBubble: text, overrideError: '' });
    });
  }

  window.VoteChainHelpDesk = {
    init(options = {}) {
      if (options.getContext) bridge.getContext = options.getContext;
      if (options.executeAction) bridge.executeAction = options.executeAction;
      if (options.translate) bridge.translate = options.translate;
      if (options.onToast) bridge.onToast = options.onToast;
      if (!initialized) {
        bindEvents();
        initialized = true;
      }
      applyHelpDeskChromeLanguage();
    },

    open(query = null, userLabel = null) {
      openPanel(query, userLabel);
    },

    syncLanguage(lang) {
      if (UI_PACK[lang]) {
        setHelpDeskLanguage(lang, true);
      }
    },

    reportError(message) {
      lastError = String(message || '').trim();
      if (lastError) {
        document.getElementById('helpDeskFabAlert')?.classList.remove('hidden');
      }
      renderPreflightBar();
    },

    clearError() {
      clearErrorState();
    },

    refreshPreflight() {
      renderPreflightBar();
    },

    attachInlineSolveButton(feedbackEl, errorText, queryHint = '') {
      if (!feedbackEl) return;
      feedbackEl.querySelector('.inline-helpdesk-cta')?.remove();
      const row = document.createElement('div');
      row.className = 'inline-helpdesk-cta';
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'btn btn-secondary btn-xs';
      btn.textContent = bridge.translate('helpDesk.inlineSolveBtn') || 'Solve with AI Help Desk →';
      btn.addEventListener('click', () => {
        this.reportError(errorText);
        openPanel(queryHint, errorText);
      });
      row.appendChild(btn);
      feedbackEl.appendChild(row);
    },
  };
})();
