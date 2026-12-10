from django.urls import path,include
from .views import HospitalViewset,DepartmentViewset,register_user,logout_view,DoctorViewset,LoginView,PatientViewset,AppointmentViewset,ProfileCreationView
from rest_framework.routers import DefaultRouter


router = DefaultRouter()

router.register('hospitals', HospitalViewset)
router.register('departments', DepartmentViewset)
router.register('doctors', DoctorViewset, basename='doctor')
router.register('patients', PatientViewset, basename='patient')
router.register('appointments',AppointmentViewset,basename='appointment')
router.register('profiles',ProfileCreationView,basename='profile')

urlpatterns = [
    path(
        'register/',
        register_user,
        name='register'
    ),
    path(
            'logout/',
            logout_view,
            name = 'logout'
        ),
    
    path(
        'auth/register/'
        ,register_user
        ),
        
    path(
        'auth/login/',
        LoginView.as_view()
        ),
    
    path(
        '',include(router.urls)
    )
]