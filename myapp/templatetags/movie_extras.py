from django import template

register = template.Library()

@register.filter(name='split_first')
def split_first(value):
    """
    获取字符串以 '/' 或 ',' 分隔后的第一个元素
    例如: "剧情 / 动作" -> "剧情"
    """
    if not value:
        return ""
    # 尝试多种分隔符
    for sep in ['/', ',', ' ']:
        if sep in value:
            return value.split(sep)[0].strip()
    return value.strip()
