# Locale Guard

A dependency-free Python CLI for catching broken JSON translations before deployment.

[English](#english) · [Türkçe](#türkçe)

## English

Modern applications can accumulate thousands of translation keys. A translated button may look perfect until its missing placeholder crashes interpolation, or a deleted key silently forces a fallback. Locale Guard treats translations as structured contracts rather than plain text.

### Usage

Requires Python 3.9+; no packages to install.

```sh
python3 locale_guard.py en.json tr.json de.json
python3 locale_guard.py en.json tr.json --format json
python3 locale_guard.py en.json tr.json --warn-identical
python3 -m unittest -v
```

Example reference: `{"hello":"Hello {name}"}`. Target: `{"hello":"Merhaba"}`. Locale Guard flags the missing `name` token at `/hello`.

### What it checks

- Missing and extra keys within nested objects
- Type and array-length changes
- Empty translations, changed non-text values
- Missing, extra or repeated simple placeholders such as `{name}`
- Duplicate JSON keys and invalid catalog roots
- Optional identical text notices
- Deterministic JSON or human-readable reports

Exit codes: 0 = clean, 1 = findings, 2 = unusable input. Nothing is uploaded or written by the auditor.

### Technical article: Translation files are contracts

A multilingual application carries more than translated strings. Its keys are references from application code, its placeholders carry runtime values, and its nested structure encodes expected data types. Treating locale files as contracts makes it possible to catch entire classes of errors before deploying.

Compare a canonical reference to every target and traverse both trees. Missing and extra keys reveal interface drift, while type checks detect data-shape errors. Placeholder validation should compare multisets, not position: languages may reorder words and tokens, but dropping or duplicating a token can change meaning. Identical text must be review-only because brand names and technical terms are sometimes intentionally shared.

Machine-readable reports and meaningful exit codes make this validation useful for CI. The audit is a structural quality gate, not a linguistic accuracy or cultural-localization judge. This implementation supports simple brace tokens, not full ICU MessageFormat, printf directives, or plural grammar. Those formats need specialized parsers.

## Türkçe

Locale Guard, JSON tabanlı çeviri dosyalarını yayınlamadan önce denetler. Eksik veya fazla anahtarları, veri türü değişikliklerini, boş çevirileri, dizi uzunluğu farklarını ve basit değişken yer tutucularındaki hataları bildirir.

```sh
python3 locale_guard.py en.json tr.json --format json
python3 -m unittest -v
```

### Teknik makale: Çeviri dosyaları bir sözleşmedir

Çeviri dosyalarını yalnızca metin olarak düşünmek, çok dilli uygulamalarda ortaya çıkan önemli bir hata sınıfını görünmez kılar. Anahtarlar uygulama kodunun başvurduğu sözleşmelerdir; değişkenler çalışma zamanında bir değerle değiştirilir; dizi ve nesne yapıları da kodun beklediği veri biçimidir.

Bir referans dil ile hedef dilleri ağaç yapısında karşılaştırmak, eksik veya fazladan anahtarları tespit eder. Değişkenlerin sırası dillere göre değişebildiğinden yer tutucuların çoklukları karşılaştırılmalıdır. Bir çevirinin referansla aynı olması ise her zaman hata değildir: marka ve teknik terimler değişmeden kalabilir.

JSON raporu ve anlamlı çıkış kodları bu denetimi CI süreçlerine uygun kılar. Araç dilin doğallığını veya çevirinin kültürel doğruluğunu ölçmez. ICU MessageFormat ve printf sözdizimi bu ilk sürümün kapsamı dışındadır.

## Tests

Nine standard-library unit tests cover nested keys, tokens, arrays, types, duplicates, JSON Pointer paths and exit codes.

## Maintainer / Proje sahibi

**Murat Sönmez — Toolivoz founder / Toolivoz kurucusu**

- [GitHub](https://github.com/muroo09)
- [Toolivoz](https://toolivoz.com)

MIT licensed. Contributions welcome.
