import React from "react";
import { useTranslation } from "./index";

// Fixed-position control. It does not alter the layout or the app's CSS.
export default function LanguageSwitcher() {
  const { language, setLanguage } = useTranslation();
  return (
    <select
      value={language}
      onChange={(event) => setLanguage(event.target.value)}
      aria-label={language === "ko" ? "언어 선택" : "Select language"}
      style={{
        position: "fixed", right: 12, bottom: 12, zIndex: 10000,
        padding: "5px 9px", border: "1px solid #ddd", borderRadius: 8,
        backgroundColor: "white", color: "#222", fontSize: 13,
        boxShadow: "0 1px 5px rgba(0,0,0,0.08)",
      }}
    >
      <option value="ko">한국어</option>
      <option value="en">English</option>
    </select>
  );
}
