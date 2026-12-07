<div dir="rtl">

# التثبيت والإعداد

## من الجوال بس (٥ دقايق)

١. افتح **claude.ai** من متصفح الجوال (سفاري أو كروم) بنفس حسابك.
٢. افتح القائمة، ثم **Customize**، ثم تبويب **Plugins**. إذا ما طلع، فعّل «نسخة سطح المكتب» في المتصفح وحدّث الصفحة.
٣. في Personal plugins اضغط **+** ثم **Add marketplace** واكتب: `yasserlhmd/studio-hub`
٤. اضغط **Install** على Content Studio، وفعّل **Sync automatically** عشان كل تحديث يوصلك تلقائياً.
٥. من Settings ثم Capabilities: فعّل **Code execution and file creation** و**Artifacts**.
٦. ارجع لتطبيق Claude وقول «جهز هويتي». Claude يفحص اللي عندك ويثبت الناقص بنفسه، وبعدين ٣ جولات أسئلة قصيرة.

**تأكد إن Content Studio هو اللي يرد:** افتح **محادثة جديدة** بعد التثبيت أو التحديث عشان تنحمل آخر نسخة، وبعدين:
- ابدأ رسالتك بـ **Content Studio:** مثل `Content Studio: كاروسيل عن المنيو الجديد`.
- أو اكتب **/** واختر مهارة، مثل `/content-studio:intake` لأي طلب محتوى، `/content-studio:setup` لفحص الإعداد، `/content-studio:studio-hub` لصفحة الاستوديو.
- إذا جاك رد عام بدون هويتك، أعد الطلب مع `/content-studio:intake`.

بعدها كل شي من تطبيق الجوال: صوت، صور ومقاطع من الألبوم، وصفحة الاستوديو للموافقة وتبديل الحساب.

## الإضافات المجانية بالترتيب (اختياري، كلها من الجوال)

كل خطوة تحتاج اللي قبلها بس:

١. **حساباتك جاهزة:** انستقرام احترافي (Creator أو Business)، صفحة فيسبوك أنت مشرفها، قناة يوتيوب موثقة.
٢. **منصة الربط (مثل Composio)** ثم ربط كل قناة، للنشر والنتائج.
٣. **Hugging Face:** من claude.ai ثم Plugins ثم Add ثم **Custom connector** بالعنوان `https://huggingface.co/mcp?login`، سجّل دخول ووافق، بعدين أضف المساحات من [حدود المجاني](limits.md) في huggingface.co/settings/mcp، واحذف موصل Hugging Face اللي من المعرض (المساحات فيه مقفلة)، وابدأ محادثة جديدة. هذا يعطيك صور وشخصيات وتغيير صوت ومزامنة شفايف مجاناً.
٤. **Groq:** سوّ مفتاح من console.groq.com وحطه بس في نموذج منصة الربط الآمن (تطبيق groqcloud). ترجمة نصية عربية بنموذج كبير مجاناً.
٥. **Kaggle:** وثّق رقم جوالك في الإعدادات أولاً، بعدين من API Tokens اضغط Generate وانسخ التوكن الجديد (يبدأ بـ KGAT_) بزر النسخ، وحطه في الخانة الوحيدة بنموذج منصة الربط (تطبيق kaggle). معالج رسوميات مجاني حوالي ٣٠ ساعة بالأسبوع.
٦. **الإضافات المدفوعة:** بس إذا وحدة تستاهل لك. شوف [الإضافات المدفوعة](paid-options.md).

لا تلصق أي مفتاح في المحادثة. إذا صار، احذفه من موقع المزود وسوّ واحد جديد.

قول «شنو ناقصني» بأي وقت وClaude يقولك وش خلص ووش الخطوة الجاية.

## طرق ثانية

- **ملف .plugin:** نزّله من صفحة الإصدارات على GitHub وارفعه من Customize ثم Plugins. التحديث يدوي.
- **فريق أو شركة (Team وEnterprise):** المالك يضيفه من إعدادات المنظمة ثم Plugins & skills ثم Sync from GitHub.
- **Claude Code:** `/plugin marketplace add yasserlhmd/studio-hub` ثم `/plugin install content-studio@content-studio`

## التحديثات

مع Sync automatically تنزل لحالها.

- **المحادثة المفتوحة تبقى على النسخة اللي بدأت فيها.** Content Studio ينحمّل مرة وحدة لما تبدأ المحادثة، فالتحديث يوصل للمحادثات الجديدة بس. ابدأ كل شغل جديد في محادثة جديدة.
- **عشان تتأكد إن آخر نسخة وصلت:** Customize ثم Plugins ثم **Check for updates** على متجر Content Studio. سوّها بعد أي إصدار تبيه فوراً، حتى لو Sync automatically مفعّل، لأن المزامنة التلقائية أحياناً تتأخر.
- **Claude ينبهك:** في بداية المحادثة يقارن Content Studio نسخته بآخر نسخة على GitHub، وإذا نسختك أقدم يكتب لك سطر واحد بعد الجواب.
- **كم نسختي؟** اسأل في أي محادثة: "كم نسخة Content Studio؟"
 بعد كل تحديث، صفحة الاستوديو تحدّث نفسها (بياناتك ما تنمس) وتعرض «الجديد في Content Studio» مرة وحدة.

## مواقع مسموحة (اختياري)

لازم بس للنماذج المحلية داخل مساحة Claude (ترجمة Groq وموصل Hugging Face ما يحتاجونه). إذا Claude قال إن التحميل محظور، أضف `huggingface.co` في Settings ثم Capabilities (قائمة المواقع المسموحة).

## الأدوات على جهازك (اختياري)

```bash
python3 -m venv ~/.content-studio && source ~/.content-studio/bin/activate
python3 install/check.py --install
python3 install/check.py --models
python3 install/check.py
```

## الحذف

احذف الإضافة من Customize ثم Plugins. صفحة الاستوديو تبقى في الـ artifacts لين تحذفها.

التفاصيل الكاملة بالإنجليزي: [installation.md](../installation.md)

</div>
