from rest_framework.routers import DefaultRouter

from .views import TaskViewSet

router = DefaultRouter()
router.register("tasks", TaskViewSet, basename="tasks")
urlpatterns = router.urls

# Preserve the old nested task routes without mounting another API root.
legacy_router = DefaultRouter()
legacy_router.include_root_view = False
legacy_router.register("tasks", TaskViewSet, basename="tasks")
legacy_urlpatterns = legacy_router.urls
