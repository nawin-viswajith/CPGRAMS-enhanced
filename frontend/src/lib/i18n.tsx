"use client";

import { createContext, useContext, useEffect, useState } from "react";

export type LangCode = "en" | "hi" | "ta" | "te";

export const LANGUAGES: { code: LangCode; label: string }[] = [
  { code: "en", label: "English" },
  { code: "hi", label: "हिन्दी" },
  { code: "ta", label: "தமிழ்" },
  { code: "te", label: "తెలుగు" },
];

// A genuine, demonstrable subset — the nav and home page — not a claim of
// full-site translation. See PROMPT.md: "do not claim full multilingual
// coverage if it is not actually implemented."
const STRINGS = {
  skipToMain: { en: "Skip to Main Content", hi: "मुख्य सामग्री पर जाएँ", ta: "முதன்மை உள்ளடக்கத்திற்குச் செல்க", te: "ప్రధాన కంటెంట్‌కు వెళ్లండి" },
  textSize: { en: "Text Size", hi: "फ़ॉन्ट आकार", ta: "எழுத்து அளவு", te: "అక్షర పరిమాణం" },
  home: { en: "Home", hi: "होम", ta: "முகப்பு", te: "హోమ్" },
  lodgeGrievance: { en: "Lodge Grievance", hi: "शिकायत दर्ज करें", ta: "புகார் அளிக்க", te: "ఫిర్యాదు నమోదు చేయండి" },
  viewStatus: { en: "View Status", hi: "स्थिति देखें", ta: "நிலையைப் பார்", te: "స్థితిని చూడండి" },
  departments: { en: "Departments", hi: "विभाग", ta: "துறைகள்", te: "శాఖలు" },
  redressProcess: { en: "Redress Process", hi: "निवारण प्रक्रिया", ta: "தீர்வு செயல்முறை", te: "పరిష్కార ప్రక్రియ" },
  signInRegister: { en: "Sign In / Register", hi: "साइन इन / पंजीकरण", ta: "உள்நுழை / பதிவு", te: "సైన్ ఇన్ / నమోదు" },
  signOut: { en: "Sign Out", hi: "साइन आउट", ta: "வெளியேறு", te: "సైన్ అవుట్" },
  dashboard: { en: "Dashboard", hi: "डैशबोर्ड", ta: "டாஷ்போர்டு", te: "డాష్‌బోర్డ్" },
  tagline: {
    en: "Citizen Grievance Accountability Platform — Hackathon Prototype",
    hi: "नागरिक शिकायत जवाबदेही मंच — हैकाथॉन प्रोटोटाइप",
    ta: "குடிமக்கள் புகார் பொறுப்புக்கூறல் தளம் — ஹேக்கத்தான் முன்மாதிரி",
    te: "పౌర ఫిర్యాదు జవాబుదారీ వేదిక — హ్యాకథాన్ ప్రోటోటైప్",
  },
  heroTitle: { en: "Tell us what went wrong.", hi: "हमें बताएं क्या गलत हुआ।", ta: "என்ன தவறு நடந்தது என்று சொல்லுங்கள்.", te: "ఏమి తప్పు జరిగిందో మాకు చెప్పండి." },
  heroSubtitle: {
    en: "We'll identify who is responsible, hold them to a deadline, and show you proof once it's actually fixed — not just a status update.",
    hi: "हम पहचानेंगे कि कौन जिम्मेदार है, उन्हें समय सीमा के भीतर बांधेंगे, और वास्तव में ठीक होने पर आपको प्रमाण दिखाएंगे।",
    ta: "பொறுப்பானவர் யார் என்பதை கண்டறிந்து, காலக்கெடு நிர்ணயித்து, உண்மையில் சரி செய்யப்பட்டதற்கான ஆதாரத்தை காண்பிப்போம்.",
    te: "ఎవరు బాధ్యులో గుర్తించి, గడువుకు కట్టుబడి, నిజంగా పరిష్కరించబడిన తర్వాత రుజువు చూపిస్తాము.",
  },
  lodgePublicGrievance: { en: "Lodge Public Grievance →", hi: "सार्वजनिक शिकायत दर्ज करें →", ta: "பொது புகார் அளிக்க →", te: "ప్రజా ఫిర్యాదు నమోదు చేయండి →" },
  statRegistered: { en: "Grievances registered", hi: "दर्ज शिकायतें", ta: "பதிவான புகார்கள்", te: "నమోదైన ఫిర్యాదులు" },
  statResolved: { en: "Resolved with verified evidence", hi: "सत्यापित प्रमाण के साथ हल", ta: "சரிபார்க்கப்பட்ட ஆதாரத்துடன் தீர்க்கப்பட்டது", te: "ధృవీకరించిన ఆధారాలతో పరిష్కరించబడింది" },
  statOrgs: { en: "Government organisations mapped", hi: "मैप की गई सरकारी संस्थाएं", ta: "வரைபடமிடப்பட்ட அரசு அமைப்புகள்", te: "మ్యాప్ చేసిన ప్రభుత్వ సంస్థలు" },
  cardLodgeTitle: { en: "Lodge Public Grievance", hi: "सार्वजनिक शिकायत दर्ज करें", ta: "பொது புகார் அளிக்க", te: "ప్రజా ఫిర్యాదు నమోదు చేయండి" },
  cardLodgeDesc: {
    en: "Describe your problem in your own words — voice or text, in your language.",
    hi: "अपनी समस्या अपने शब्दों में बताएं — आवाज़ या टेक्स्ट, अपनी भाषा में।",
    ta: "உங்கள் பிரச்சனையை உங்கள் வார்த்தைகளில் விவரிக்கவும் — குரல் அல்லது உரை, உங்கள் மொழியில்.",
    te: "మీ సమస్యను మీ మాటల్లో వివరించండి — వాయిస్ లేదా టెక్స్ట్, మీ భాషలో.",
  },
  cardStatusTitle: { en: "View Status", hi: "स्थिति देखें", ta: "நிலையைப் பார்", te: "స్థితిని చూడండి" },
  cardStatusDesc: {
    en: "Track an existing complaint and see exactly why it's assigned, delayed, or resolved.",
    hi: "किसी मौजूदा शिकायत को ट्रैक करें और देखें कि वह क्यों सौंपी गई, देरी हुई या हल हुई।",
    ta: "ஏற்கனவே உள்ள புகாரைக் கண்காணித்து, அது ஏன் ஒதுக்கப்பட்டது என்பதைப் பாருங்கள்.",
    te: "ఇప్పటికే ఉన్న ఫిర్యాదును ట్రాక్ చేసి, అది ఎందుకు కేటాయించబడిందో చూడండి.",
  },
  cardDeptTitle: { en: "Departments", hi: "विभाग", ta: "துறைகள்", te: "శాఖలు" },
  cardDeptDesc: {
    en: "Browse the government organisation directory this platform routes complaints through.",
    hi: "उस सरकारी संगठन निर्देशिका को देखें जिसके माध्यम से यह मंच शिकायतें भेजता है।",
    ta: "இந்த தளம் புகார்களை அனுப்பும் அரசு அமைப்பு அடைவைப் பார்க்கவும்.",
    te: "ఈ వేదిక ఫిర్యాదులను పంపే ప్రభుత్వ సంస్థల డైరెక్టరీని బ్రౌజ్ చేయండి.",
  },
} as const;

export type StringKey = keyof typeof STRINGS;

interface LanguageState {
  lang: LangCode;
  setLang: (l: LangCode) => void;
  t: (key: StringKey) => string;
}

const LanguageContext = createContext<LanguageState | null>(null);
const STORAGE_KEY = "grievancelens_lang";

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<LangCode>("en");

  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY) as LangCode | null;
    if (saved && LANGUAGES.some((l) => l.code === saved)) setLangState(saved);
  }, []);

  const setLang = (l: LangCode) => {
    setLangState(l);
    localStorage.setItem(STORAGE_KEY, l);
  };

  const t = (key: StringKey) => STRINGS[key][lang] || STRINGS[key].en;

  return <LanguageContext.Provider value={{ lang, setLang, t }}>{children}</LanguageContext.Provider>;
}

export function useLanguage(): LanguageState {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error("useLanguage must be used within LanguageProvider");
  return ctx;
}
