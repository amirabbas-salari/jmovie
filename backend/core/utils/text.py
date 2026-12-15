from django.utils.text import slugify

LIST_DESCRIPTION_MAX_CHARS = 240


def truncate_description(text, max_chars=LIST_DESCRIPTION_MAX_CHARS):
    text = (text or "").strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def generate_unique_slug(model_cls, value, *, fallback="item", exclude_pk=None):
    base = slugify(value) or fallback
    slug = base
    counter = 1
    qs = model_cls.objects.all()
    if exclude_pk is not None:
        qs = qs.exclude(pk=exclude_pk)
    while qs.filter(slug=slug).exists():
        counter += 1
        slug = f"{base}-{counter}"
    return slug
