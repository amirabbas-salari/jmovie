# پروکسی مخصوص منبع دانلود: سایت دوم لینک‌ها را فقط به IP ایران
# نشان می‌دهد و بک‌اند ممکن است روی هاست خارجی باشد.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('content_agent', '0005_agentrun_auto_removed_count_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='agentsettings',
            name='download_source_proxy',
            field=models.CharField(
                blank=True,
                default='',
                help_text='پروکسی مخصوص گرفتن از سایت دوم (مثل http://127.0.0.1:8080)؛ وقتی بک‌اند روی هاست خارجی است و سایت دوم لینک را فقط به IP ایران می‌دهد',
                max_length=500,
            ),
        ),
    ]
