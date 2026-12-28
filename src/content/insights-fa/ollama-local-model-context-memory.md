---
title: "اجرای محلی مدل‌های زبانی با Ollama؛ اندازه مدل، طول Context و مدیریت حافظه"
description: "تفاوت اندازه فایل مدل و مصرف RAM و VRAM در Ollama، تنظیم Context، بررسی CPU/GPU و یک آزمایش کنترل‌شده برای عیب‌یابی حافظه."
summary: "حجم فایل مدل با مصرف واقعی حافظه برابر نیست. وزن‌ها، KV Cache و سربار اجرا را جدا کنید و Context واقعی و محل بارگذاری را با یک پروتکل قابل تکرار بررسی کنید. اعداد نمونه نظری هستند، نه Benchmark سخت‌افزار."
category: "اتوماسیون و مهندسی هوش مصنوعی"
datePublished: 2026-12-13
dateModified: 2026-12-13
keywords:
  - "اجرای محلی Ollama"
  - "خطای حافظه Ollama"
  - "تنظیم Context"
  - "KV Cache"
  - "کوانتیزیشن مدل"
  - "RAM و VRAM"
image: "/images/ollama-local-memory.svg"
imageAlt: "نمای شماتیک وزن‌ها، KV Cache و سربار اجرا؛ بدون ادعای اندازه‌گیری حافظه."
draft: false
sources:
  - title: "Ollama — Context length"
    url: "https://docs.ollama.com/context-length"
  - title: "Ollama — FAQ"
    url: "https://docs.ollama.com/faq"
  - title: "Ollama — Generate API"
    url: "https://docs.ollama.com/api/generate"
  - title: "Ollama — List running models"
    url: "https://docs.ollama.com/api/ps"
  - title: "Ollama — Troubleshooting"
    url: "https://docs.ollama.com/troubleshooting"
  - title: "Ollama library — llama3.2:1b"
    url: "https://ollama.com/library/llama3.2:1b"
---

## چرا حجم فایل مدل با مصرف حافظه برابر نیست؟

فایل مدل عمدتاً وزن‌ها و اطلاعات لازم برای ذخیره مدل را نگهداری می‌کند. موتور استنتاج هنگام اجرا علاوه بر وزن‌ها، به حافظه موقت، وضعیت Attention و فضای لازم برای عملیات محاسباتی نیاز دارد. Context، تعداد درخواست‌های هم‌زمان، Backend، RAM و VRAM آزاد مشخص می‌کنند که مدل در کدام بخش سیستم بارگذاری شود. بنابراین ابتدا وضعیت واقعی مدل را اندازه بگیریم، نه اینکه تنها از روی حجم دانلود درباره سخت‌افزار قضاوت کنیم.

<img src="/images/ollama-local-memory.svg" alt="نمای شماتیک وزن‌ها، KV Cache و سربار اجرا؛ بدون ادعای اندازه‌گیری حافظه." width="1600" height="900" loading="lazy">

## ۱. اندازه نظری وزن‌ها

اگر مدل N پارامتر داشته باشد و هر وزن به‌طور ایده‌آل با b بیت نمایش داده شود، فضای نظری وزن‌ها N × b / 8 بایت است. برای یک مدل فرضی هفت میلیارد پارامتری:

| دقت وزن | فضای نظری (گیگابایت ده‌دهی) |
| --- | ---: |
| ۱۶ بیت | ۱۴ |
| ۸ بیت | ۷ |
| ۴ بیت | ۳٫۵ |

این جدول محاسبه نظری است، نه اندازه‌گیری Ollama. فایل GGUF واقعی شامل فراداده Quantization و تنسورهایی با دقت متفاوت است. نام مدل یا تعداد پارامترها نیز دقت واقعی آن را تضمین نمی‌کند. جزئیات Tag نصب‌شده را بررسی کنید. Quantization شدیدتر ممکن است حافظه کمتری بخواهد، ولی کیفیت پاسخ را کاهش دهد؛ کیفیت باید روی مسئله هدف ارزیابی شود.

## ۲. Context Length و KV Cache

Context بودجه توکن‌هایی است که مدل برای ورودی، تاریخچه، قطعات بازیابی‌شده و ادامه پاسخ در اختیار دارد. توکن معادل کلمه نیست؛ تعداد توکن‌ها در زبان‌ها و مدل‌های مختلف تفاوت دارد. Context بزرگ‌تر همیشه بهتر نیست و باید در محدودیت پشتیبانی‌شده مدل و حافظه دستگاه قرار بگیرد.

برای یک Transformer متداول Decoder-only با KV Cache متراکم، تخمین ساده حافظه یک دنباله چنین است:

KV bytes ≈ 2 × L × Hkv × d × T × s

در این رابطه L تعداد لایه‌های Attention، Hkv تعداد سرهای Key/Value، d بُعد هر سر، T تعداد توکن‌های Cache و s تعداد بایت هر عنصر است. ضریب ۲ به Key و Value مربوط می‌شود. در مدل فرضی ۳۲ لایه با ۸ سر KV، بُعد ۱۲۸ و Cache از نوع FP16، مقدار نظری برای ۴۰۹۶ توکن ۵۱۲ MiB، برای ۸۱۹۲ توکن ۱ GiB و برای ۱۶۳۸۴ توکن ۲ GiB است. درخواست‌های هم‌زمان ممکن است این بودجه را بیشتر کنند. این اعداد به مدل نمونه 1B نسبت داده نمی‌شوند؛ تخصیص حافظه، Sliding Window، Backend و Quantization کش بر مقدار واقعی اثر دارند.

## ۳. بررسی محل بارگذاری CPU و GPU

Ollama را از مسیر رسمی نصب کنید و از مدل محلی غیرابری استفاده کنید. دستورهای PowerShell زیر در صورت نبود مدل، یک مدل کوچک را دانلود می‌کنند. Tag ممکن است در آینده تغییر کند؛ نسخه و Digest واقعی را ثبت کنید.

```powershell
ollama --version
ollama pull llama3.2:1b
ollama list
ollama show llama3.2:1b
ollama ps
```

ستون PROCESSOR در ollama ps مشخص می‌کند مدل روی CPU، GPU یا ترکیبی از آن‌ها قرار دارد. اجرای CPU به‌خودی‌خود خطا نیست، ولی ممکن است سرعت کمتر باشد. SIZE و size_vram گزارش موتور درباره مدل بارگذاری‌شده هستند، نه حداکثر مصرف RAM پردازش یا کل VRAM دستگاه. در حافظه یکپارچه، RAM و GPU مانند دو مخزن مستقل رفتار نمی‌کنند. حافظه سیستم و ابزار پایش GPU را جداگانه بررسی کنید.

مستندات رسمی Context Length فعلی پیش‌فرض وابسته به سخت‌افزار را توضیح می‌دهند، درحالی‌که FAQ نمونه ۴۰۹۶ توکن را نیز دارد. به همین دلیل بهتر است مقدار num_ctx صریح تنظیم و context_length واقعی خوانده شود.

## ۴. آزمایش کنترل‌شده روی داده ساختگی

هدف، مقایسه Contextهای ۲۰۴۸، ۴۰۹۶ و ۸۱۹۲ است؛ مدل، Prompt، سقف تولید و تعداد درخواست هم‌زمان ثابت می‌مانند. از یک محیط محلی اختصاصی و بدون بار دیگر استفاده کنید. در صورت نیاز پیش از راه‌اندازی همان محیط آزمایشی، Parallelism را روی یک تنظیم کنید؛ تنظیمات سرویس مشترک را تغییر ندهید. Prompt عمداً کوتاه و ساختگی است؛ بنابراین آزمایش درباره تخصیص Context است، نه کیفیت در ورودی‌های بلند.

دستورها را فقط روی سرور اختصاصی محلی در `127.0.0.1:11434` اجرا کنید؛ مطمئن شوید CLI نیز به همین سرور متصل است (تنظیم `OLLAMA_HOST` را بررسی کنید). تخلیه مدل با همان API و `keep_alive: 0` انجام می‌شود.

```powershell
$ErrorActionPreference = 'Stop'
$model = 'llama3.2:1b'
$base = 'http://127.0.0.1:11434'
$prompt = 'Return three numbered tips for organizing a fictional reading list.'
foreach ($ctx in @(2048, 4096, 8192)) {
    # Dedicated test instance only: do not unload a shared service's model.
    $running = Invoke-RestMethod "$base/api/ps"
    if (@($running.models | Where-Object { $_ -ne $null }).Count -gt 0) {
        throw 'Test instance must start with no loaded models.'
    }
    $body = @{ model = $model; prompt = $prompt; stream = $false;
        keep_alive = '5m'; options = @{ num_ctx = $ctx; num_predict = 64;
            temperature = 0; seed = 42 } } | ConvertTo-Json -Depth 5
    try {
        $r = Invoke-RestMethod -Uri "$base/api/generate" -Method Post `
            -ContentType 'application/json' -Body $body -TimeoutSec 300
        $ps = Invoke-RestMethod "$base/api/ps"
        $loaded = @($ps.models | Where-Object { $_.name -eq $model })
        if ($loaded.Count -ne 1 -or $r.done -ne $true) {
            throw 'Generation or loaded-model verification failed.'
        }
        $m = $loaded[0]
        $tokPerSec = if ($r.eval_duration -gt 0) {
            [math]::Round($r.eval_count * 1e9 / $r.eval_duration, 2)
        } else { $null }
        [pscustomobject]@{
            requested_ctx = $ctx; actual_ctx = $m.context_length
            digest = $m.digest; loaded_bytes = $m.size; vram_bytes = $m.size_vram
            prompt_tokens = $r.prompt_eval_count; output_tokens = $r.eval_count
            done_reason = $r.done_reason; load_ns = $r.load_duration
            total_ns = $r.total_duration; decode_tokens_per_sec = $tokPerSec
        } | ConvertTo-Json -Compress
        ollama ps
        if ($LASTEXITCODE -ne 0) { throw 'ollama ps failed.' }
    } finally {
        $unload = @{ model = $model; prompt = ''; stream = $false;
            keep_alive = 0 } | ConvertTo-Json
        Invoke-RestMethod -Uri "$base/api/generate" -Method Post `
            -ContentType 'application/json' -Body $unload -TimeoutSec 60 | Out-Null
    }
}
```

اگر مرحله‌ای شکست خورد، متوقف شوید و علت را بررسی کنید. نسخه Ollama، سیستم‌عامل، CPU، GPU، RAM/VRAM آزاد، Digest، Quantization، Backend، Parallelism و Context واقعی را ثبت کنید. اگر Context واقعی با مقدار درخواست‌شده متفاوت است، مقدار واقعی را گزارش و علت محدودیت را بررسی کنید. فیلد غایب را NA بنویسید. مصرف پایه و حداکثر حافظه را حین اجرا با ابزار سیستم‌عامل و GPU ثبت کنید؛ Snapshot API حداکثر مصرف را نشان نمی‌دهد. اگر مقایسه سرعت مدنظر است، هر شرایط موفق را سه بار با مدل از پیش تخلیه‌شده تکرار و میانه و دامنه را گزارش کنید. بارگذاری سرد با سرعت تولید گرم تفاوت دارد.

| Context درخواستی | Context واقعی | حافظه مدل (بایت) | VRAM (بایت) | توکن خروجی بر ثانیه | حداکثر RAM/VRAM |
| --- | --- | --- | --- | --- | --- |
| ۲۰۴۸ | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود |
| ۴۰۹۶ | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود |
| ۸۱۹۲ | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود | اندازه‌گیری شود |

زمان eval_duration بر حسب نانوثانیه است. در صورت مثبت بودن مخرج، سرعت تولید خروجی برابر eval_count × 10^9 / eval_duration است. total_duration و load_duration را جداگانه گزارش کنید. دلیل توقف تولید را از done_reason بررسی کنید؛ ممکن است پاسخ به سقف خروجی رسیده باشد. این پروتکل بر اساس مستندات رسمی آماده شده است؛ در محیط نگارش، Runtime Ollama و سخت‌افزار هدف در دسترس نبودند و آزمایش واقعی اجرا نشده است. هیچ عدد ساختگی به عنوان Benchmark گزارش نشده است.

## ۵. جدول عیب‌یابی

| نشانه | مسیر بررسی |
| --- | --- |
| مدل بارگذاری نمی‌شود یا خطای کمبود حافظه دارد | RAM/VRAM آزاد، مدل‌های بارگذاری‌شده و لاگ‌ها را بررسی کنید؛ در محیط اختصاصی با مدل کوچک‌تر یا Context کمتر تکرار کنید. |
| مدل اجرا می‌شود ولی سرعت کم است | PROCESSOR، پشتیبانی GPU و بار دیگر پردازش‌ها را بررسی کنید؛ زمان بارگذاری و تولید را جدا کنید. |
| Prompt کوتاه موفق و سند بلند ناموفق است | طول واقعی Context و تعداد توکن را بررسی کنید؛ ابتدا تاریخچه یا قطعات بازیابی را کوتاه کنید. |
| یک درخواست موفق است ولی چند درخواست هم‌زمان خطا می‌دهند | ابتدا درخواست‌ها را ترتیبی اجرا و سپس محدودیت هم‌زمانی و تعداد مدل‌های بارگذاری‌شده را بررسی کنید. |
| پس از پاسخ حافظه آزاد نمی‌شود | keep_alive و مدل‌های فعال را بررسی کنید؛ فقط مدل آزمایشی خود را در حالت بیکار تخلیه کنید. |
| Context واقعی با مقدار درخواستی متفاوت است | نسخه، حداکثر Context مدل و گزینه‌های Runtime را بررسی کنید. |

برای استفاده صرفاً محلی، مدل غیرابری انتخاب کنید و در صورت نیاز قابلیت‌های ابری را طبق راهنمای رسمی غیرفعال کنید. API محلی بدون احراز هویت را مستقیماً در شبکه نامطمئن منتشر نکنید. داده واقعی و محرمانه را در Promptهای تست یا لاگ‌ها قرار ندهید. در ویندوز لاگ برنامه در مسیر LOCALAPPDATA/Ollama، در macOS در پوشه لاگ Ollama و در Linux مبتنی بر systemd با journalctl قابل بررسی است. پیش از اشتراک‌گذاری، اطلاعات محرمانه و مسیرهای شخصی را حذف کنید.

Flash Attention و Quantization کش KV در شرایط پشتیبانی‌شده می‌توانند مصرف حافظه را کاهش دهند. آن‌ها را در یک آزمایش کنترل‌شده جداگانه بررسی کنید، نه به‌عنوان اولین راه‌حل. Quantization وزن‌ها و Quantization کش دو تنظیم مستقل‌اند و اثر کیفیت به مدل و مسئله وابسته است.

## ۶. انتخاب منطقی مدل و Context

کوچک‌ترین مدل و Contextی را انتخاب کنید که در ارزیابی واقعی مسئله موفق باشد. فضای کافی برای سیستم‌عامل و سربار Runtime کنار بگذارید و مصرف حداکثری را اندازه بگیرید. هر بار یک متغیر را تغییر دهید. اگر Context بزرگ فقط برای جبران ورودی غیرضروری استفاده می‌شود، بازیابی اطلاعات یا خلاصه‌سازی را اصلاح کنید. سازگاری یک مدل با دستگاه مشخص را بدون شواهد همان دستگاه یا شرایط واقعاً قابل مقایسه تضمین نکنید.

مطالعه مرتبط: [از نمونه اولیه AI تا محصول](/fa/insights/from-ai-prototype-to-usable-product/)، [آموزش عملی n8n با اعتبارسنجی خروجی](/fa/insights/n8n-ai-workflow-webhook-validated-output/) و [اعتبارسنجی داده](/fa/insights/practical-data-validation-ai-ready-pipelines/).

## پرسش‌های متداول

**آیا مدل چهار گیگابایتی حتماً در VRAM چهار گیگابایتی اجرا می‌شود؟** خیر؛ حافظه Runtime و بار دیگر پردازش‌ها هم باید جا شوند و ممکن است بخشی از مدل به CPU منتقل شود.

**آیا کاهش Context حجم فایل دانلودشده را کم می‌کند؟** خیر؛ بودجه توکن Runtime تغییر می‌کند، نه فایل وزن‌ها.

**آیا Context بزرگ‌تر همیشه کیفیت پاسخ را بهتر می‌کند؟** خیر؛ ارتباط اطلاعات ورودی، محدودیت مدل و ارزیابی مسئله تعیین‌کننده‌اند.

**آیا ollama ps برای اندازه‌گیری حداکثر VRAM کافی است؟** خیر؛ این دستور وضعیت مدل‌های بارگذاری‌شده را در همان لحظه نشان می‌دهد، نه قله مصرف کل دستگاه.

راهنماهای مرتبط: [پیاده‌سازی RAG برای قوانین کسب‌وکار در n8n؛ بازیابی و ارزیابی](/fa/insights/rag-business-rules-n8n/).
