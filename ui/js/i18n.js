/**
 * Krypcode Desktop — UI languages (English, Korean, Japanese)
 *
 * index.html marks text to translate with data-i18n (plain text),
 * data-i18n-html (text with markup), data-i18n-placeholder and
 * data-i18n-label (aria-label). app.js uses t() and setText() for the text
 * it writes itself. The language comes from the Python side (app/i18n.py):
 * the one the user picked before, else the system language.
 *
 * MESSAGES must stay valid JSON between the markers below:
 * tests/test_i18n.py reads it to check that every language has every key.
 */

const LANGUAGES = ["en", "ko", "ja"];

const MESSAGES = /* messages:start */ {
  "en": {
    "app.tagline": "Offline · No network · No storage",
    "lang.label": "Language",
    "tab.generate": "Generate",
    "tab.builder": "Builder",
    "tab.translate": "Translate",
    "gen.empty": "Click <strong>Generate</strong> to create a random Cipher Map",
    "gen.new": "Generate New",
    "gen.saveImage": "Save as Image",
    "gen.saveJson": "Save as JSON",
    "gen.encryptTitle": "Encrypt with this map",
    "gen.placeholder": "Type your secret message here (English & numbers only)...",
    "field.message": "Message",
    "hint.englishOnly": "English letters, numbers, and common punctuation only.",
    "msg.englishOnly": "Message must contain only English characters, numbers, and basic punctuation.",
    "btn.encrypt": "Encrypt",
    "btn.copy": "Copy",
    "btn.copied": "Copied ✓",
    "btn.addThread": "+ Add to Thread",
    "btn.back": "← Back",
    "section.encryptedOutput": "Encrypted Output",
    "cb.desc": "Define a unique code for each character. Codes must be 2–4 characters (lowercase letters and digits only), and each must be unique.",
    "cb.randomFill": "Random Fill (Empty)",
    "cb.randomAll": "Randomize All",
    "cb.reset": "Reset All",
    "cb.code": "code",
    "cb.proceed": "Proceed to Encrypt",
    "cb.encryptTitle": "Encrypt with your custom map",
    "cb.placeholder": "Type your secret message here...",
    "cb.saveImage": "Save Map as Image",
    "cb.saveJson": "Save Map as JSON",
    "cb.duplicate": "⚠ Duplicate codes detected.",
    "cb.prefix": "⚠ A code must not start with another code (e.g. ab and abc). Change the marked codes.",
    "cb.count": "{filled}/36 codes defined.",
    "cb.valid": "✓ All codes valid and unique.",
    "tr.desc": "Upload or paste a Cipher Map (JSON), then paste the encrypted text to decode it.",
    "tr.upload": "Upload JSON File",
    "tr.orPaste": "or paste below",
    "tr.encryptedText": "Encrypted Text",
    "tr.encodedPlaceholder": "Paste the encrypted text here...",
    "tr.translate": "Translate",
    "tr.decoded": "Decoded Result",
    "tr.loaded": "✓ Map loaded: {count} mappings",
    "tr.invalid": "⚠ Invalid JSON format",
    "tr.fileError": "⚠ Could not load this file as a Cipher Map.",
    "thread.title": "Thread",
    "thread.empty": "Encrypted messages will appear here",
    "thread.save": "Save Thread",
    "thread.clear": "Clear All",
    "thread.expand": "Expand",
    "thread.collapse": "Collapse",
    "thread.confirmClear.one": "Clear all {n} thread entry?\n\nThis cannot be undone.",
    "thread.confirmClear": "Clear all {n} thread entries?\n\nThis cannot be undone.",
    "footer.offline": "100% Offline",
    "footer.local": "No data leaves this device"
  },
  "ko": {
    "app.tagline": "오프라인 · 네트워크 없음 · 저장 없음",
    "lang.label": "언어",
    "tab.generate": "생성",
    "tab.builder": "빌더",
    "tab.translate": "번역",
    "gen.empty": "<strong>새로 생성</strong>을 눌러 무작위 Cipher Map을 만드세요",
    "gen.new": "새로 생성",
    "gen.saveImage": "이미지로 저장",
    "gen.saveJson": "JSON으로 저장",
    "gen.encryptTitle": "이 맵으로 암호화",
    "gen.placeholder": "비밀 메시지를 입력하세요 (영문과 숫자만)...",
    "field.message": "메시지",
    "hint.englishOnly": "영문, 숫자, 기본 문장부호만 쓸 수 있습니다.",
    "msg.englishOnly": "메시지에는 영문, 숫자, 기본 문장부호만 쓸 수 있습니다.",
    "btn.encrypt": "암호화",
    "btn.copy": "복사",
    "btn.copied": "복사됨 ✓",
    "btn.addThread": "+ 스레드에 추가",
    "btn.back": "← 뒤로",
    "section.encryptedOutput": "암호화 결과",
    "cb.desc": "문자마다 고유한 코드를 정하세요. 코드는 2–4자(영문 소문자와 숫자만)이고, 모두 서로 달라야 합니다.",
    "cb.randomFill": "빈 칸 무작위 채우기",
    "cb.randomAll": "전체 무작위",
    "cb.reset": "전체 초기화",
    "cb.code": "코드",
    "cb.proceed": "암호화로 진행",
    "cb.encryptTitle": "직접 만든 맵으로 암호화",
    "cb.placeholder": "비밀 메시지를 입력하세요...",
    "cb.saveImage": "맵을 이미지로 저장",
    "cb.saveJson": "맵을 JSON으로 저장",
    "cb.duplicate": "⚠ 중복된 코드가 있습니다.",
    "cb.prefix": "⚠ 다른 코드로 시작하는 코드는 쓸 수 없습니다(예: ab와 abc). 표시된 코드를 바꾸세요.",
    "cb.count": "코드 {filled}/36개 입력됨.",
    "cb.valid": "✓ 모든 코드가 올바르고 겹치지 않습니다.",
    "tr.desc": "Cipher Map(JSON)을 올리거나 붙여 넣은 다음, 암호문을 붙여 넣어 해독하세요.",
    "tr.upload": "JSON 파일 올리기",
    "tr.orPaste": "또는 아래에 붙여 넣기",
    "tr.encryptedText": "암호문",
    "tr.encodedPlaceholder": "암호문을 여기에 붙여 넣으세요...",
    "tr.translate": "번역",
    "tr.decoded": "해독 결과",
    "tr.loaded": "✓ 맵을 불러왔습니다: {count}개 매핑",
    "tr.invalid": "⚠ JSON 형식이 올바르지 않습니다",
    "tr.fileError": "⚠ 이 파일을 Cipher Map으로 불러올 수 없습니다.",
    "thread.title": "스레드",
    "thread.empty": "암호화한 메시지가 여기에 표시됩니다",
    "thread.save": "스레드 저장",
    "thread.clear": "모두 지우기",
    "thread.expand": "펼치기",
    "thread.collapse": "접기",
    "thread.confirmClear.one": "스레드 항목 {n}개를 모두 지울까요?\n\n되돌릴 수 없습니다.",
    "thread.confirmClear": "스레드 항목 {n}개를 모두 지울까요?\n\n되돌릴 수 없습니다.",
    "footer.offline": "100% 오프라인",
    "footer.local": "데이터가 이 기기 밖으로 나가지 않습니다"
  },
  "ja": {
    "app.tagline": "オフライン · ネットワークなし · 保存なし",
    "lang.label": "言語",
    "tab.generate": "生成",
    "tab.builder": "ビルダー",
    "tab.translate": "翻訳",
    "gen.empty": "<strong>新規生成</strong>をクリックして、ランダムな Cipher Map を作成します",
    "gen.new": "新規生成",
    "gen.saveImage": "画像で保存",
    "gen.saveJson": "JSONで保存",
    "gen.encryptTitle": "このマップで暗号化",
    "gen.placeholder": "秘密のメッセージを入力（英字と数字のみ）...",
    "field.message": "メッセージ",
    "hint.englishOnly": "英字、数字、一般的な句読点のみ使用できます。",
    "msg.englishOnly": "メッセージには英字、数字、基本的な句読点のみ使用できます。",
    "btn.encrypt": "暗号化",
    "btn.copy": "コピー",
    "btn.copied": "コピー済み ✓",
    "btn.addThread": "+ スレッドに追加",
    "btn.back": "← 戻る",
    "section.encryptedOutput": "暗号化の結果",
    "cb.desc": "文字ごとに固有のコードを決めてください。コードは2〜4文字（英小文字と数字のみ）で、すべて異なる必要があります。",
    "cb.randomFill": "空欄をランダムに入力",
    "cb.randomAll": "すべてランダム",
    "cb.reset": "すべてリセット",
    "cb.code": "コード",
    "cb.proceed": "暗号化へ進む",
    "cb.encryptTitle": "カスタムマップで暗号化",
    "cb.placeholder": "秘密のメッセージを入力...",
    "cb.saveImage": "マップを画像で保存",
    "cb.saveJson": "マップをJSONで保存",
    "cb.duplicate": "⚠ 重複したコードがあります。",
    "cb.prefix": "⚠ 別のコードで始まるコードは使えません（例：ab と abc）。マークされたコードを変更してください。",
    "cb.count": "{filled}/36 個のコードを入力済み。",
    "cb.valid": "✓ すべてのコードが有効で、重複はありません。",
    "tr.desc": "Cipher Map（JSON）をアップロードまたは貼り付けてから、暗号文を貼り付けて解読します。",
    "tr.upload": "JSON ファイルをアップロード",
    "tr.orPaste": "または下に貼り付け",
    "tr.encryptedText": "暗号文",
    "tr.encodedPlaceholder": "暗号文をここに貼り付けてください...",
    "tr.translate": "翻訳",
    "tr.decoded": "解読の結果",
    "tr.loaded": "✓ マップを読み込みました：{count} 件のマッピング",
    "tr.invalid": "⚠ JSON の形式が正しくありません",
    "tr.fileError": "⚠ このファイルは Cipher Map として読み込めません。",
    "thread.title": "スレッド",
    "thread.empty": "暗号化したメッセージがここに表示されます",
    "thread.save": "スレッドを保存",
    "thread.clear": "すべて消去",
    "thread.expand": "展開",
    "thread.collapse": "折りたたむ",
    "thread.confirmClear.one": "スレッドの {n} 件をすべて消去しますか？\n\n元に戻せません。",
    "thread.confirmClear": "スレッドの {n} 件をすべて消去しますか？\n\n元に戻せません。",
    "footer.offline": "100% オフライン",
    "footer.local": "データはこのデバイスの外に出ません"
  }
} /* messages:end */;

let currentLanguage = "en";

function t(key, params = {}) {
  const text = MESSAGES[currentLanguage][key] ?? MESSAGES.en[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (match, name) => (name in params ? String(params[name]) : match));
}

// Writes translated text into an element and remembers the key, so that a
// later language change rewrites it too.
function setText(el, key, params) {
  el.dataset.i18n = key;
  if (params) el.dataset.i18nParams = JSON.stringify(params);
  else delete el.dataset.i18nParams;
  el.textContent = t(key, params);
}

function applyLanguage(language) {
  currentLanguage = LANGUAGES.includes(language) ? language : "en";
  const root = document.documentElement;
  root.lang = currentLanguage;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const params = el.dataset.i18nParams ? JSON.parse(el.dataset.i18nParams) : undefined;
    el.textContent = t(el.dataset.i18n, params);
  });
  // Only our own strings from MESSAGES go through innerHTML.
  document.querySelectorAll("[data-i18n-html]").forEach((el) => {
    el.innerHTML = t(el.dataset.i18nHtml);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-label]").forEach((el) => {
    el.setAttribute("aria-label", t(el.dataset.i18nLabel));
  });
  const select = document.getElementById("lang-select");
  if (select) select.value = currentLanguage;
  root.classList.remove("i18n-pending");
}
