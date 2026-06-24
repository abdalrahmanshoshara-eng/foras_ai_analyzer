# محلل الفرص الذكي — Foras Khadra AI Opportunity Analyzer

> ميزة ذكاء اصطناعي مدمجة في منصة **فرص خضراء** لتحويل وصف الفرصة الطويل إلى بطاقة منظمة جاهزة للنشر.

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![Django](https://img.shields.io/badge/Django-5.2-green)](https://djangoproject.com)
[![Gemini](https://img.shields.io/badge/Gemini_API-2.5_Flash-orange)](https://ai.google.dev)
[![Tests](https://img.shields.io/badge/Tests-12%2F12_passing-brightgreen)](#تشغيل-الاختبارات)

---

## 🎯 المشكلة التي يحلها المشروع

فريق المحتوى في منصة فرص خضراء يستقبل يومياً عشرات الفرص المكتوبة بأوصاف طويلة وغير منظمة.
عملية قراءة كل فرصة واستخراج: النوع، الوسوم، الجمهور المستهدف، الموعد النهائي، والشروط — تستهلك وقتاً كبيراً وتحتمل أخطاء بشرية.

**هذا المشروع يحل المشكلة** عبر تحليل الوصف تلقائياً باستخدام Gemini API وإنتاج بطاقة منظمة في ثوانٍ.

---

## ✨ ما ينتجه التطبيق

| الحقل | الوصف |
|-------|-------|
| `title_suggestion` | عنوان مقترح جاهز للنشر |
| `summary` | ملخص لا يتجاوز 500 حرف |
| `opportunity_type` | منحة / تدريب / وظيفة / مسابقة / زمالة / تطوع / مؤتمر / أخرى |
| `tags` | 3–8 وسوم ذات صلة |
| `target_audience` | الجمهور المستهدف |
| `countries` | الدول المذكورة في الفرصة |
| `deadline` | الموعد النهائي للتقديم |
| `urgency` | عاجلة / قريبة / متوسطة / غير محددة |
| `eligibility` | شروط الأهلية |
| `application_steps` | خطوات التقديم |
| `why_relevant` | لماذا تناسب جمهور فرص خضراء |
| `confidence` | درجة ثقة النموذج 0–100 |

---

## 🏗️ التقنيات المستخدمة

| التقنية | الإصدار | الغرض |
|---------|---------|-------|
| Python | 3.11+ | لغة البرمجة الأساسية |
| Django | 5.2 | إطار عمل الويب |
| Pydantic | 2.x | التحقق من صحة البيانات وتعريف الـ Schema |
| Google Gemini API | `google-genai 2.x` | نموذج الذكاء الاصطناعي |
| Gunicorn | 23.x | WSGI server للإنتاج |
| WhiteNoise | 6.9 | تقديم الملفات الثابتة في الإنتاج |
| HTML/CSS/JS | — | واجهة مستخدم عربية RTL |

---

## 🧠 Design Patterns المستخدمة

```
analyzer/services/
├── providers.py        ← Provider Pattern (AIProvider ABC)
│                           MockAIProvider / GeminiAIProvider
├── factory.py          ← Factory Pattern (get_ai_provider)
├── analyzer_service.py ← Service Layer / Use Case
├── schemas.py          ← Pydantic Schemas (DTO)
├── prompt_builder.py   ← Builder Pattern
└── exceptions.py       ← Custom Exception Hierarchy
```

**لماذا هذا التصميم؟**
- `AIProvider` كـ Abstract Base Class يجعل تبديل Gemini بأي مزود آخر ممكناً بدون تغيير سطر في الـ Views
- `MockAIProvider` يتيح تشغيل كامل الاختبارات بدون API Key
- طبقة `_normalize_analysis_payload()` تجعل استجابات Gemini المتفاوتة متوافقة مع الـ Schema الصارم
- `Thin Views`: الـ Views مسؤولة فقط عن استقبال الطلب وإرجاع الاستجابة

---

## 🗂️ بنية المشروع

```
foras_ai_analyzer/
├── analyzer/
│   ├── services/
│   │   ├── analyzer_service.py   # Use Case رئيسي
│   │   ├── factory.py            # Factory لاختيار المزود
│   │   ├── providers.py          # Mock + Gemini providers
│   │   ├── prompt_builder.py     # بناء الـ prompt
│   │   ├── schemas.py            # Pydantic models
│   │   └── exceptions.py        # Custom exceptions
│   ├── tests/
│   │   ├── test_views.py
│   │   ├── test_providers.py
│   │   ├── test_schemas.py
│   │   └── test_gemini_normalization.py
│   ├── views.py
│   └── urls.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── templates/analyzer/index.html
├── static/analyzer/
│   ├── css/style.css
│   └── js/app.js
├── data/sample_opportunities.json
├── .env.example
├── .gitignore
├── Procfile
├── requirements.txt
└── manage.py
```

---

## 🚀 التشغيل محلياً

### المتطلبات الأساسية
- Python 3.11+
- مفتاح Gemini API (اختياري — يمكن التشغيل بـ `AI_PROVIDER=mock`)

### الخطوات

```bash
# 1. استنساخ المشروع
git clone https://github.com/abdalrahmanshoshara-eng/foras-ai-analyzer.git
cd foras-ai-analyzer

# 2. إنشاء بيئة افتراضية
python -m venv venv

# على Linux/Mac:
source venv/bin/activate
# على Windows:
.\venv\Scripts\activate

# 3. تثبيت المتطلبات
pip install -r requirements.txt

# 4. إنشاء ملف .env
cp .env.example .env
# عدّل .env وأضف مفتاح Gemini إذا أردت

# 5. تشغيل migrations
python manage.py migrate

# 6. التحقق من سلامة الإعداد
python manage.py check

# 7. تشغيل السيرفر
python manage.py runserver
```

ثم افتح: `http://127.0.0.1:8000`

---

## 🔑 إعداد Gemini API

1. اذهب إلى [Google AI Studio](https://aistudio.google.com/app/apikey)
2. أنشئ مفتاح API جديد
3. أضفه في ملف `.env`:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=مفتاحك_هنا
GEMINI_MODEL=gemini-2.5-flash-lite
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=قيمة_سرية_طويلة
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

> **ملاحظة:** إذا أردت التجربة بدون مفتاح، استخدم `AI_PROVIDER=mock` وسيعمل المشروع بمزود وهمي محلي.

لإنشاء `DJANGO_SECRET_KEY`:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 🧪 تشغيل الاختبارات

```bash
python manage.py test --verbosity=2
```

**نتيجة متوقعة:**
```
Ran 12 tests in 0.024s
OK
```

| ملف الاختبار | ما يختبره |
|--------------|-----------|
| `test_views.py` | API endpoints: home، analyze، حالات الخطأ |
| `test_providers.py` | MockAIProvider واستخراج JSON |
| `test_schemas.py` | Pydantic validation للمدخلات والمخرجات |
| `test_gemini_normalization.py` | طبقة التطبيع لاستجابات Gemini |

---

## ☁️ النشر على Render

### Build Command:
```
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

### Start Command:
```
gunicorn config.wsgi:application
```

### Environment Variables:

| المفتاح | القيمة |
|---------|--------|
| `AI_PROVIDER` | `gemini` |
| `GEMINI_API_KEY` | مفتاحك من Google AI Studio |
| `GEMINI_MODEL` | `gemini-2.5-flash-lite` |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_SECRET_KEY` | قيمة عشوائية طويلة |
| `DJANGO_ALLOWED_HOSTS` | `.onrender.com,localhost,127.0.0.1` |

---

## 💡 أمثلة استخدام

**طلب:**
```json
POST /api/analyze/
{
  "description": "تعلن جامعة أوروبية عن منحة لدراسة الطاقة المتجددة للطلاب الدوليين. يشترط إجادة اللغة الإنجليزية وتقديم خطاب دافع. الموعد النهائي: 31-01-2026."
}
```

**استجابة:**
```json
{
  "ok": true,
  "provider": "gemini",
  "analysis": {
    "title_suggestion": "منحة دراسية في الطاقة المتجددة للطلاب الدوليين",
    "summary": "منحة بحثية تستهدف الطلاب الدوليين في مجال الطاقة المتجددة...",
    "opportunity_type": "منحة",
    "tags": ["منحة", "الطاقة المتجددة", "الطلاب الدوليون"],
    "target_audience": ["الطلاب الجامعيون"],
    "deadline": "31-01-2026",
    "urgency": "قريبة",
    "eligibility": ["إجادة اللغة الإنجليزية", "تقديم خطاب دافع"],
    "application_steps": ["تجهيز الأوراق", "التقديم عبر الرابط الرسمي"],
    "why_relevant": "تناسب جمهور فرص خضراء لأنها تفتح باب التعليم العالي...",
    "confidence": 88
  }
}
```

---

## 🔒 ملاحظات الأمان

- ملف `.env` **لا يُرفع** على GitHub أبداً (محمي بـ `.gitignore`)
- `GEMINI_API_KEY` يُقرأ فقط من متغيرات البيئة، لا يظهر في الكود
- `DEBUG=False` إلزامي في الإنتاج
- `SECRET_KEY` يجب أن تكون قيمة فريدة ولا تُشارك مطلقاً

---

## 🔗 الروابط

- **GitHub:** https://github.com/abdalrahmanshoshara-eng/foras-ai-analyzer
- **Live Demo:** *(سيُضاف بعد النشر على Render)*
