from django.contrib import admin
from .models import Movie, UserInfo, UserAction

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'score', 'date', 'type')
    search_fields = ('title', 'actors')
    list_filter = ('type',)

@admin.register(UserInfo)
class UserInfoAdmin(admin.ModelAdmin):
    list_display = ('username', 'nickname', 'email', 'sex', 'age', 'occupation', 'registration', 'is_staff')
    search_fields = ('username', 'nickname')
    list_filter = ('registration', 'is_staff', 'sex', 'age', 'occupation')
    list_editable = ('nickname',)

@admin.register(UserAction)
class UserActionAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'action_type', 'created_at')
    # 按行为类型和时间过滤
    list_filter = ('action_type', 'created_at')
    # 搜索功能
    search_fields = ('user__username', 'movie__title')
    # 设置只读字段，防止手动修改行为数据
    readonly_fields = ('created_at',)
