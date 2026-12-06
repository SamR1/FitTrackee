import type { Locale } from 'date-fns'
import {
  // be,
  bg,
  // bn,
  ca,
  cs,
  // da,
  de,
  enUS,
  es,
  eu,
  // fi,
  fr,
  gl,
  hr,
  it,
  // lt,
  nb,
  nl,
  pl,
  pt,
  ru,
  // sl,
  // sv,
  // ta,
  tr,
  zhCN,
} from 'date-fns/locale'

import type { TLanguage } from '@/types/locales'

export const isLanguageSupported = (
  language: string
): language is TLanguage => {
  return [
    // 'be',
    'bg',
    // 'bn',
    'ca',
    'cs',
    // 'da',
    'de',
    'en',
    'es',
    'eu',
    // 'fi',
    'fr',
    'gl',
    'hr',
    'it',
    // 'kab',
    // 'lt',
    'nb',
    'nl',
    'pl',
    'pt',
    'ru',
    // 'sl',
    // 'ta',
    'tr',
    // 'sv',
    'zh_Hans',
  ].includes(language)
}

export const localeFromLanguage: Record<TLanguage, Locale> = {
  // be: be,
  bg: bg,
  // bn: bn,
  ca: ca,
  cs: cs,
  // da: da,
  de: de,
  en: enUS,
  es: es,
  eu: eu,
  // fi: fi,
  fr: fr,
  gl: gl,
  hr: hr,
  it: it,
  kab: enUS, // fallback: date-fns has no Kabyle locale
  // lt: lt,
  nb: nb,
  nl: nl,
  pl: pl,
  pt: pt,
  ru: ru,
  // sl: sl,
  // sv: sv,
  // ta: ta,
  tr: tr,
  zh_Hans: zhCN,
}

export const languageLabels: Record<TLanguage, string> = {
  // be: 'Беларуская мова', // Belarusian
  bg: 'български (48%)', // Bulgarian
  // bn: 'বাংলা',  // Bengali
  ca: 'Català (55%)', // Catalan
  cs: 'Česky (47%)', // Czech
  // da: 'Dansk', // Danish
  de: 'Deutsch (94%)', // German
  en: 'English',
  es: 'Español (64%)', // Spanish
  eu: 'Euskara (96%)', // Basque
  fr: 'Français', // French
  gl: 'Galego (96%)', // Galician
  hr: 'Hrvatski (96%)', // Croatian
  it: 'Italiano (95%)', // Italian
  // lt: 'Lietuvių kalba', // Lithuanian
  nl: 'Nederlands (95%)', // Dutch
  nb: 'Norsk bokmål (40%)', // Norwegian Bokmål
  pl: 'Polski (95%)', // Polish
  pt: 'Português (48%)', // Portuguese
  ru: 'Русский (90%)', // Russian
  // sl: 'Slovenščina', // Slovenian
  // sv: 'Svenska', // Swedish
  // fi: 'Suomi', // Finnish
  kab: 'Taqbaylit (5%)', // Kabyle
  tr: 'Türkçe (94%)', // Turkish
  // ta: 'தமிழ்', // Tamil
  zh_Hans: '中文（简体）(94%)', // Chinese (Simplified Han script)
}

export const availableLanguages = Object.keys(languageLabels).map((l) => {
  return { label: languageLabels[l as TLanguage], value: l }
})
