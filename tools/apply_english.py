"""Minimal additive Korean/English patch for original Capstone_Jeju.

Usage from the repository root:
    python tools/apply_english.py

Safety: prepares/validates all edits in memory, makes backups, then writes.
Never overwrites original CSS, API functions, algorithms, routes, or JSX layout.
"""
from pathlib import Path
from datetime import datetime
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "frontend" / "src"
BACKUPS = ROOT / "english_original_backups"


def literal(text, old, new, label, *, min_count=1, max_count=None):
    count = text.count(old)
    if count < min_count or (max_count is not None and count > max_count):
        raise ValueError(f"{label}: expected {min_count}..{max_count or 'any'} occurrences, found {count}: {old!r}")
    return text.replace(old, new)


def regex(text, pattern, replacement, label, flags=0, count=1):
    result, n = re.subn(pattern, replacement, text, count=count, flags=flags)
    if n != 1:
        raise ValueError(f"{label}: expected one match, found {n}")
    return result


def patch_app(text):
    if 'from "./i18n"' in text:
        raise ValueError("App.js: translation module already appears to be installed")
    text = 'import { LanguageProvider } from "./i18n";\nimport LanguageSwitcher from "./i18n/LanguageSwitcher";\n' + text
    text = literal(text, '<BrowserRouter>', '<LanguageProvider>\n      <BrowserRouter>\n        <LanguageSwitcher />', 'App: router opening', max_count=1)
    text = literal(text, '</BrowserRouter>', '</BrowserRouter>\n    </LanguageProvider>', 'App: router closing', max_count=1)
    return text


def patch_survey(text):
    if 'from "../i18n"' in text:
        raise ValueError("SurveyPage.js: translation module already appears to be installed")
    text = 'import { useTranslation } from "../i18n";\n' + text
    text = regex(text, r'(function\s+SurveyPage\s*\(\s*\)\s*\{)', r'\1\n  const { t } = useTranslation();', 'Survey: hook')
    text = regex(text, r'(function\s+OptionBtn\s*\([^)]*\)\s*\{)', r'\1\n  const { t } = useTranslation();', 'OptionBtn: hook')
    text = literal(text, '{label}', '{t("survey.options." + label, label)}', 'Survey: section and button labels', min_count=2)
    text = literal(text, '어떤 여행을 원하시나요?', '{t("survey.title")}', 'Survey: heading', max_count=1)
    text = literal(text, '선택한 취향과 실시간 날씨를 반영해서 최적 동선을 추천해드려요', '{t("survey.subtitle")}', 'Survey: subtitle', max_count=1)
    text = literal(text, 'alert("모든 항목을 선택해주세요.");', 'alert(t("survey.required"));', 'Survey: validation', max_count=1)
    text = literal(text, '"추천 생성 중..."', 't("survey.loading")', 'Survey: loading', max_count=1)
    text = literal(text, '"추천 경로 생성하기"', 't("survey.generate")', 'Survey: submit', max_count=1)
    # This is a display-only error message; keep axios request and navigation untouched.
    text, number = re.subn(
        r'setError\("추천 서버에 연결할 수 없습니다\.[^;]*?백엔드가 실행 중인지 확인해주세요\."\);',
        'setError(t("survey.apiError"));',
        text, count=1, flags=re.DOTALL,
    )
    if number != 1:
        print('NOTICE: survey API error string differs; left unchanged.')
    return text


def patch_map(text):
    if 'from "../i18n"' in text:
        raise ValueError("MapPage.js: translation module already appears to be installed")
    text = 'import { useTranslation } from "../i18n";\n' + text
    text = regex(text, r'(function\s+MapPage\s*\(\s*\)\s*\{)', r'\1\n  const { t } = useTranslation();', 'Map: hook')
    text = literal(text, '{recommendation ? "추천 동선" : "오늘의 추천 동선"}',
                   '{recommendation ? t("map.routeTitle") : t("map.todayRouteTitle")}', 'Map: title', max_count=1)
    text = literal(text, '총 거리:', '{t("map.totalDistance")}:', 'Map: distance label', max_count=1)
    text = literal(text, '날씨:', '{t("map.weather")}:', 'Map: weather label', max_count=1)
    text = literal(text, '{recommendation.is_rainy ? "비" : "맑음"}',
                   '{recommendation.is_rainy ? t("weather.rain") : t("weather.clear")}', 'Map: weather status', max_count=1)
    text = literal(text, '{recommendation.message}',
                   '{t("map.serverMessage." + recommendation.message, recommendation.message)}', 'Map: API message', max_count=1)
    # Keep the places array, map setup and routing unchanged. Translate only displayed props, if present.
    for name in ('duration', 'type'):
        old = f'{name}={{place.{name}}}'
        if old in text:
            text = text.replace(old, f'{name}={{t("place.{name}." + place.{name}, place.{name})}}')
    return text


def patch_weather(text):
    if 'from "../i18n"' in text:
        raise ValueError("WeatherBar.js: translation module already appears to be installed")
    text = 'import { useTranslation } from "../i18n";\n' + text
    text = regex(text, r'(function\s+WeatherBar\s*\(\s*\)\s*\{)', r'\1\n  const { t } = useTranslation();', 'Weather: hook')
    text = literal(text, '{weather.ptyText}', '{t("weather.condition." + weather.ptyText, weather.ptyText)}', 'Weather: condition', max_count=1)
    text = literal(text, '제주시', '{t("weather.jejuCity")}', 'Weather: Jeju city label', max_count=1)
    text = literal(text, '풍속 {weather.wsd}', '{t("weather.wind")} {weather.wsd}', 'Weather: wind label', max_count=1)
    text = literal(text, '날씨 불러오는 중...', '{t("weather.loading")}', 'Weather: loading', max_count=1)
    text = literal(text, '오후 3시 이후 강풍 예보 — 실외 일정 자동 조정됨', '{t("weather.windNotice")}', 'Weather: banner', max_count=1)
    # Source uses a styled air-quality label. Translate the text while keeping every existing tag and style.
    text = text.replace('미세먼지 좋음', '{t("weather.airQualityGood")}')
    return text


def patch_place_card(text):
    # Not required for route logic; just show localized type and duration where direct JSX props are rendered.
    if 'from "../i18n"' in text:
        raise ValueError("PlaceCard.js: translation module already appears to be installed")
    if not re.search(r'(?:function|const)\s+PlaceCard\b', text):
        raise ValueError('PlaceCard.js: unexpected component declaration')
    if '{type}' not in text and '{duration}' not in text:
        print('NOTICE: PlaceCard labels are not direct JSX expressions; leaving this file unchanged.')
        return text
    text = 'import { useTranslation } from "../i18n";\n' + text
    # Both classic function and arrow-function forms are supported.
    if re.search(r'function\s+PlaceCard\s*\(', text):
        text = regex(text, r'(function\s+PlaceCard\s*\([^)]*\)\s*\{)', r'\1\n  const { t } = useTranslation();', 'PlaceCard: hook')
    else:
        text = regex(text, r'(const\s+PlaceCard\s*=\s*\([^)]*\)\s*=>\s*\{)', r'\1\n  const { t } = useTranslation();', 'PlaceCard: hook')
    text = text.replace('{duration}', '{t("place.duration." + duration, duration)}')
    text = text.replace('{type}', '{t("place.type." + type, type)}')
    return text


def main():
    if not (SRC / 'App.js').exists():
        sys.exit('ERROR: Run this script from the real Capstone_Jeju project; frontend/src/App.js is missing.')
    if BACKUPS.exists():
        sys.exit('ERROR: A previous English patch backup exists. Restore/inspect it before applying again.')

    patchers = {
        'App.js': patch_app,
        'pages/SurveyPage.js': patch_survey,
        'pages/MapPage.js': patch_map,
        'components/WeatherBar.js': patch_weather,
        'components/PlaceCard.js': patch_place_card,
    }
    originals, edited = {}, {}
    try:
        for name, patch in patchers.items():
            target = SRC / name
            before = target.read_text(encoding='utf-8-sig')
            after = patch(before)
            originals[name] = before
            if before != after:
                edited[name] = after
    except (OSError, ValueError) as exc:
        sys.exit(f'ERROR: No original files have been changed. {exc}')

    BACKUPS.mkdir(parents=True)
    for name, before in originals.items():
        if name not in edited:
            continue
        dest = BACKUPS / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(before, encoding='utf-8')
    for name, after in edited.items():
        (SRC / name).write_text(after, encoding='utf-8')
        print('Updated only text-related JSX:', name)
    print('Done. Original source copies: ', BACKUPS)
    print('No original CSS, routes, React state, or backend algorithm was modified.')


if __name__ == '__main__':
    main()
