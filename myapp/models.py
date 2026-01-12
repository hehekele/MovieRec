from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
# Create your models here.

class Movie(models.Model):
    title = models.CharField(max_length=255, verbose_name="电影标题")
    score = models.FloatField(null=True, blank=True, verbose_name="评分")
    date = models.DateField(null=True, blank=True, verbose_name="发布日期")
    poster = models.URLField(max_length=255, null=True, blank=True, verbose_name="海报链接")
    actors = models.CharField(max_length=255, null=True, blank=True, verbose_name="演员表")
    regions = models.CharField(max_length=255, null=True, blank=True, verbose_name="地区")
    type = models.CharField(max_length=255, null=True, blank=True, verbose_name="类型")
    summary = models.TextField(null=True, blank=True, verbose_name="简介")

    class Meta:
        verbose_name = "电影"
        verbose_name_plural = "电影集"

    def __str__(self):
        return self.title

class UserManager(BaseUserManager):
    def _create_user(self, username, password, email, **kwargs):
        if not username:
            raise ValueError("请传入用户名！")
        if not password:
            raise ValueError("请传入密码！")
        if not email:
            raise ValueError("请传入邮箱地址！")

        user = self.model(username=username, email=email, **kwargs)
        user.set_password(password)
        user.save()
        return user

    def create_user(self, username, password, email, **kwargs):
        kwargs['is_superuser'] = False
        return self._create_user(username, password, email, **kwargs)

    def create_superuser(self, username, password, email, **kwargs):
        kwargs['is_superuser'] = True
        kwargs['is_staff'] = True
        kwargs['is_active'] = True
        return self._create_user(username, password, email, **kwargs)



class UserInfo(AbstractBaseUser, PermissionsMixin):
    user_ID = models.CharField(max_length=32, null=False, verbose_name="用户ID")
    username = models.CharField(max_length=255, null=False, verbose_name="用户名", unique=True)
    password = models.CharField(max_length=255, null=False, verbose_name="用户密码")
    nickname = models.CharField(max_length=255, null=False, verbose_name="用户昵称")
    # 设置偏好标签用于冷启动
    fav_types = models.CharField(max_length=255, null=True, blank=True, verbose_name="偏好标签")

    sex_choice = (
        ('M', "男"),
        ('F', "女")
    )
    sex = models.CharField(max_length=1, choices=sex_choice, null=False, verbose_name="性别", default='M')
    
    AGE_CHOICES = (
        (1, "18岁以下"),
        (18, "18-24岁"),
        (25, "25-34岁"),
        (35, "35-44岁"),
        (45, "45-49岁"),
        (50, "50-55岁"),
        (56, "56岁以上"),
    )
    age = models.IntegerField(choices=AGE_CHOICES, verbose_name="年龄段", default=25)

    OCCUPATION_CHOICES = (
        (0, "其他"), (1, "学术/教育"), (2, "艺术家"), (3, "行政/管理"),
        (4, "大学生/研究生"), (5, "客服"), (6, "医疗/保健"), (7, "执行/管理"),
        (8, "农民"), (9, "家庭主妇"), (10, "中小学生"), (11, "律师"),
        (12, "程序员"), (13, "退休"), (14, "销售/市场"), (15, "科学家"),
        (16, "自雇"), (17, "技术员/工程师"), (18, "工匠/个体户"), (19, "待业"),
        (20, "作家"),
    )
    occupation = models.IntegerField(choices=OCCUPATION_CHOICES, verbose_name="职业", default=0)

    email = models.EmailField(null=False, verbose_name="邮箱", unique=False)
    registration = models.DateTimeField(auto_now_add=True, verbose_name="创建时间", null=False)
    # 兼容 Django Admin 管理后台
    is_staff = models.BooleanField(default=False, verbose_name="是否是员工")
    is_active = models.BooleanField(default=True, verbose_name="是否活跃")

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']
    EMAIL_FIELD = 'email'

    objects = UserManager()

    def __str__(self):
        return self.username
# 用户行为跟踪
class UserAction(models.Model):
    ACTION_CHOICES = (
        ('click', '点击'),
        ('score', '评分'),
        ('collect', '收藏'),
    )
    user = models.ForeignKey(UserInfo, on_delete=models.CASCADE, verbose_name="用户")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, verbose_name="电影")
    action_type = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name="行为类型")
    score = models.FloatField(null=True, blank=True, verbose_name="评分值")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="发生时间")

    class Meta:
        verbose_name = "用户行为"
        verbose_name_plural = "用户行为集"

    def __str__(self):
        return f"{self.user.username} - {self.action_type} - {self.movie.title}"
