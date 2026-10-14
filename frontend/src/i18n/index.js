import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import ko from "./locales/ko.json";
import en from "./locales/en.json";

// No extra npm packages required. Add another language dictionary here later.
const dictionaries = { ko, en };
const DEFAULT_LANGUAGE = "ko";
const LanguageContext = createContext(null);

function readInitialLanguage() {
  try {
    const stored = window.localStorage.getItem("jeju-language");
    return Object.prototype.hasOwnProperty.call(dictionaries, stored)
      ? stored
      : DEFAULT_LANGUAGE;
  } catch {
    return DEFAULT_LANGUAGE;
  }
}

export function LanguageProvider({ children }) {
  const [language, setLanguage] = useState(readInitialLanguage);

  useEffect(() => {
    document.documentElement.lang = language;
    try {
      window.localStorage.setItem("jeju-language", language);
    } catch {
      // Private-browsing/storage restrictions must not prevent translation.
    }
  }, [language]);

  const value = useMemo(() => ({
    language,
    setLanguage: (nextLanguage) => {
      if (Object.prototype.hasOwnProperty.call(dictionaries, nextLanguage)) {
        setLanguage(nextLanguage);
      }
    },
    t: (key, fallback) => dictionaries[language][key] ?? ko[key] ?? fallback ?? key,
  }), [language]);

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useTranslation() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error("useTranslation must be used inside LanguageProvider");
  }
  return context;
}
