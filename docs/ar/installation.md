<div dir="rtl">

# التثبيت والإعداد

## المستوى ١: الإضافة داخل Claude (دقيقتين)

١. فعّل **artifacts** و**تنفيذ الكود** من إعدادات Claude (Capabilities).
٢. نزّل `content-studio.plugin` من آخر إصدار على GitHub، وافتحه في Claude، واضغط قبول.
٣. اكتب `/` في محادثة جديدة. لازم تطلع لك مهارات مثل `onboarding`.
٤. قول «جهز هويتي».

**مهم:** بعض الأدوات تحتاج تنزل نماذج مجانية (الترجمة، الصوت، إزالة الخلفية، الصور المجانية). إذا Claude قال إن التحميل محظور، أضف هالمواقع في Settings > Capabilities (قائمة المواقع المسموحة):
- `huggingface.co`
- `api.openverse.org`
- `commons.wikimedia.org`

## المستوى ٢: الأدوات على جهازك (اختياري)

١. ثبت Python و FFmpeg. على CachyOS أو Arch: `sudo pacman -S python python-pip ffmpeg`
٢. افتح الطرفية في مجلد الإضافة وشغّل:

```bash
python3 -m venv ~/.content-studio && source ~/.content-studio/bin/activate
python3 install/check.py --install
python3 install/check.py --models
python3 install/check.py
```

التفاصيل الكاملة بالإنجليزي: [installation.md](../installation.md)

</div>
