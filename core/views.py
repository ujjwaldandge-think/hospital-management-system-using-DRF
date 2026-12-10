from rest_framework.decorators import api_view,permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny,IsAuthenticated
from core.serializers import UserSerializer,HospitalSerializers,DepartmentSerializer,DoctorSerializers,PatientSerializers,AppointmentSerializer,ProfileSerializer
from rest_framework import viewsets
from .models import Hospital,Department,Doctor,Patient,Appointment,Profile
from core.permissions import IsAdminOrDoctorSelfEdit,IsAdminOrReadOnly , get_role
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token
from .permissions import IsAdmin



class LoginView(APIView):
    permission_classes = [AllowAny]

    
    def post(self,request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        user = authenticate(username=username,password=password)
        
        if user is None:
            return Response({'error':'User Not found'},status=status.HTTP_400_BAD_REQUEST)
        
        token,_ = Token.objects.get_or_create(user =user)
        
        return Response({
            'token_key':token.key,
            'username':user.username,
            'role': get_role(user)
        })



class ProfileCreationView(viewsets.ModelViewSet):
    permission_classes = [IsAdmin]
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):

    serializer = UserSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    serializer.save()

    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED
    )
    
    
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):

    request.user.auth_token.delete()

    return Response(
        {'message': 'Successfully logged out'},
        status=status.HTTP_200_OK
    )
    

class HospitalViewset(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializers



class DepartmentViewset(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    queryset = Department.objects.select_related('hospital')
    serializer_class = DepartmentSerializer
    


class DoctorViewset(viewsets.ModelViewSet):
    
    serializer_class = DoctorSerializers
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        role = get_role(user)
        print("USER:", user, "| ROLE:", repr(role), "| DOCTORS:", Doctor.objects.count())
        if role == 'admin':
            return Doctor.objects.all()
        if role == 'doctor':
            return Doctor.objects.filter(user=user)
        if role == 'patient':
            return Doctor.objects.filter(appointments__patient=user.patient_profile).distinct()
        return Doctor.objects.none()

class PatientViewset(viewsets.ModelViewSet):
    
    serializer_class = PatientSerializers
    permission_classes = [IsAdminOrReadOnly]
    
    def get_queryset(self):
        
        user = self.request.user
        role = get_role(user)
        
        if role == 'admin':
            return Patient.objects.all()
        if role == 'doctor':
            return Patient.objects.filter(appointments__doctor = user.doctor_profile).distinct()
        if role == 'patient':
            return Patient.objects.filter(user=user)
        
        return Patient.objects.none()

class AppointmentViewset(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class  = AppointmentSerializer
    
    
    def get_queryset(self):
        user = self.request.user
        role = get_role(user)

        if role == 'admin':
            return Appointment.objects.all()

        if role == 'doctor':
            return Appointment.objects.filter(
                doctor=user.doctor_profile
            )

        if role == 'patient':
            return Appointment.objects.filter(
                patient=user.patient_profile
            )

        return Appointment.objects.none()